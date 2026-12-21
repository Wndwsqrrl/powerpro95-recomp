/*
 * English player names for Jikkyou Powerful Pro Yakyuu '95.
 *
 * Player names are not text: each player record (28 bytes) holds three glyph
 * codes at +0x16 (0xFFFF = blank cell) into a 4bpp sheet of 16x16 cells the
 * game uploads to VRAM x=896.. (code c sits at x 0x380 + (c&7)*4 halfwords,
 * y (c&~7)*2, wrapping by 32 halfwords for every 256 rows). One function
 * draws every name, in lineups and in the match HUD:
 *
 *   0x80078DC0  name drawer (obj, x, y, team, player). team 0/1 are the two
 *               match sides, rosters at [0x800E92F4 + team*4]; other teams
 *               at [[0x800B3DA0 + team*4]]. It reads the three codes and
 *               stores each cell's texture position in a sprite object, which
 *               keeps drawing until the next call for that object.
 *
 * The override looks the record's three codes up in the generated table
 * (translations/pp95_players_en.toml). For a known name it makes sure the
 * name's pre-rendered English cells are in an atlas slot of the sheet, points
 * the record at that slot's codes, runs the original drawer, and puts the
 * original codes back, so roster RAM never stays changed. Unknown names are
 * drawn by the original unchanged.
 *
 * The atlas reuses the sheet's own cells (codes 0..ATLAS_SLOTS*3-1), so the
 * cells keep the sheet's CLUT: index 1 face, index 2 outline. When the game
 * uploads the sheet again (LoadImage into its rectangle) the resident English
 * cells are written back before the next name is drawn. A loaded savestate
 * brings back its own VRAM, with sprites still pointing at cells in it, so the
 * slot table is read back from the restored sheet. All of this is armed only
 * while the package feature "English Text" is enabled.
 */
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "cpu_state.h"
#include "func_override.h"
#include "gpu.h"
#include "mod_plugins.h"

#define PP95_PLUGIN_ID "slps-00016.english"

/* Game addresses (POWERFUL.EXE). The Kaimakuban build (SLPS-00067) defines
 * PP95_KAIMAKUBAN: its drawer is elsewhere, with a smaller stack frame, and its
 * player records are 32 bytes with the codes at +0x18. */
#ifdef PP95_KAIMAKUBAN
#define NAME_DRAW        0x80089800u
#define MATCH_ROSTERS    0x800F8078u
#define TEAM_ROSTERS     0x800BCF48u
#define LOAD_IMAGE       0x80092EF0u
#define DRAW_SYNC        0x80092E70u
#define RECORD_SIZE      32u
#define RECORD_CODES     0x18u
#define DRAW_GUARD       0x27BDFFA8u, 0xAFBF0054u
#else
#define NAME_DRAW        0x80078DC0u
#define MATCH_ROSTERS    0x800E92F4u
#define TEAM_ROSTERS     0x800B3DA0u
#define LOAD_IMAGE       0x800854A0u
#define DRAW_SYNC        0x800853DCu
#define RECORD_SIZE      28u
#define RECORD_CODES     0x16u
#define DRAW_GUARD       0x27BDFFA0u, 0xAFBF005Cu
#endif
#define SHEET_X          896u     /* halfwords */
#define SHEET_W          96u      /* three 32-halfword columns of cells */
#define SHEET_H          256u
#define ATLAS_SLOTS      106u     /* 318 cells of the sheet's 320 */
#define CELL_BYTES       128u     /* 16x16 4bpp */

typedef struct {
    uint16_t c0, c1, c2;
    uint16_t name;
} PP95NameKey;

#include "pp95_names_table.inc"

typedef struct {
    int32_t  name;     /* -1 when free */
    uint32_t used;     /* last-use tick, for eviction */
} Slot;

static Slot     s_slot[ATLAS_SLOTS];
static int16_t  s_slot_of[PP95_NAME_COUNT];   /* -1 when not resident */
static uint32_t s_tick;
static int      s_sheet_reloaded;             /* game uploaded the sheet */
static int      s_ready;
static int      s_restored;                   /* sheet came from a savestate */
static uint64_t s_hits, s_misses, s_uploads, s_reloads, s_recovered;

static void reset_atlas(void)
{
    for (unsigned i = 0; i < ATLAS_SLOTS; ++i) { s_slot[i].name = -1; s_slot[i].used = 0; }
    for (unsigned i = 0; i < PP95_NAME_COUNT; ++i) s_slot_of[i] = -1;
    s_tick = 0;
    s_sheet_reloaded = 0;
    s_restored = 0;
    s_ready = 1;
}

static int find_name(uint16_t c0, uint16_t c1, uint16_t c2)
{
    int lo = 0, hi = PP95_KEY_COUNT - 1;
    while (lo <= hi) {
        int mid = (lo + hi) / 2;
        const PP95NameKey* k = &k_name_keys[mid];
        int cmp = k->c0 != c0 ? (k->c0 < c0 ? -1 : 1)
                : k->c1 != c1 ? (k->c1 < c1 ? -1 : 1)
                : k->c2 != c2 ? (k->c2 < c2 ? -1 : 1) : 0;
        if (cmp == 0) return k->name;
        if (cmp < 0) lo = mid + 1; else hi = mid - 1;
    }
    return -1;
}

/* VRAM position (halfwords) of a glyph code's cell, as the drawer computes it. */
static void cell_pos(uint32_t code, uint32_t* x, uint32_t* y)
{
    *x = SHEET_X + (code & 7u) * 4u;
    *y = (code & ~7u) * 2u;
    while (*y >= SHEET_H) { *y -= SHEET_H; *x += 32u; }
}

/* Nonzero when atlas slot `slot` of VRAM holds exactly name `name`'s cells. */
static int slot_holds(unsigned slot, int name)
{
    const uint8_t* p = k_name_cells[name];
    for (unsigned c = 0; c < 3; ++c) {
        uint32_t x, y;
        cell_pos(slot * 3u + c, &x, &y);
        for (unsigned row = 0; row < 16; ++row)
            for (unsigned col = 0; col < 4; ++col, p += 2)
                if (gpu_vram_peek((int)(x + col), (int)(y + row)) !=
                    (uint16_t)(p[0] | (p[1] << 8))) return 0;
    }
    return 1;
}

/* Rebuild the slot table from the sheet a savestate restored. Names on screen
 * keep their slots, and a later name cannot be written over them. */
static void on_savestate(void)
{
    reset_atlas();
    for (unsigned i = 0; i < ATLAS_SLOTS; ++i)
        for (unsigned n = 0; n < PP95_NAME_COUNT; ++n)
            if (s_slot_of[n] < 0 && slot_holds(i, (int)n)) {
                s_slot[i].name = (int32_t)n;
                s_slot_of[n] = (int16_t)i;
                s_recovered++;
                break;
            }
    s_restored = 1;
}

/* Call a no-argument game function, keeping every register as it was so the
 * drawer still gets its own arguments afterwards. */
static void guest_call0(CPUState* cpu, uint32_t target)
{
    uint32_t saved[32];
    memcpy(saved, cpu->gpr, sizeof saved);
    cpu->gpr[29] = (saved[29] - 0x200u) & ~7u;
    cpu->gpr[4] = 0;
    func_override_guest_call(cpu, target, saved[31]);
    memcpy(cpu->gpr, saved, sizeof saved);
}

/* Write a name's three cells into atlas slot `slot`. The staging buffer is
 * guest stack below the caller's frame; nothing runs between filling it and
 * the synchronous upload. */
static void upload_slot(CPUState* cpu, unsigned slot)
{
    const uint8_t* cells = k_name_cells[s_slot[slot].name];
    const uint32_t buf = ((cpu->gpr[29] - 0x400u) & ~7u) - CELL_BYTES;
    for (unsigned c = 0; c < 3; ++c) {
        for (uint32_t i = 0; i < CELL_BYTES; i += 4) {
            const uint8_t* p = cells + c * CELL_BYTES + i;
            psx_mod_write_word(buf + i, (uint32_t)p[0] | ((uint32_t)p[1] << 8) |
                                        ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24));
        }
        uint32_t x, y;
        cell_pos(slot * 3u + c, &x, &y);
        psx_mod_psyq_load_image(x, y, 4, 16, buf);
    }
    s_uploads++;
}

static unsigned claim_slot(CPUState* cpu, int name, int* synced)
{
    /* After a savestate, cells this build does not recognise (an older font)
     * may still be on screen in the low slots; fill free slots from the top. */
    unsigned best = s_restored ? ATLAS_SLOTS - 1u : 0u;
    for (unsigned n = 0; n < ATLAS_SLOTS; ++n) {
        const unsigned i = s_restored ? ATLAS_SLOTS - 1u - n : n;
        if (s_slot[i].name < 0) { best = i; break; }
        if (s_slot[i].used < s_slot[best].used) best = i;
    }
    if (s_slot[best].name >= 0) s_slot_of[s_slot[best].name] = -1;
    s_slot[best].name = name;
    s_slot_of[name] = (int16_t)best;
    if (!*synced) { guest_call0(cpu, DRAW_SYNC); *synced = 1; }
    upload_slot(cpu, best);
    return best;
}

/* ---- 0x80078DC0 name drawer ---------------------------------------------- */
static int name_draw(CPUState* cpu)
{
    if (!s_ready) reset_atlas();
    uint32_t team = cpu->gpr[7] & 0xFFFFu;
    if (team >= 14) team %= 14;
    uint32_t player = psx_mod_read_half(cpu->gpr[29] + 0x10u);
    if (player >= 24) player %= 24;

    uint32_t roster = team < 2 ? psx_mod_read_word(MATCH_ROSTERS + team * 4u)
                               : psx_mod_read_word(psx_mod_read_word(TEAM_ROSTERS + team * 4u));
    if ((roster & 0x1FFFFFu) == 0 || (roster >> 24) != 0x80u) return 0;
    const uint32_t rec = roster + player * RECORD_SIZE + RECORD_CODES;
    const uint16_t c0 = psx_mod_read_half(rec), c1 = psx_mod_read_half(rec + 2),
                   c2 = psx_mod_read_half(rec + 4);
    const int name = find_name(c0, c1, c2);
    if (name < 0) { s_misses++; return 0; }

    int synced = 0;
    if (s_sheet_reloaded) {
        /* The game's queued sheet upload must land before ours. */
        guest_call0(cpu, DRAW_SYNC);
        synced = 1;
        for (unsigned i = 0; i < ATLAS_SLOTS; ++i)
            if (s_slot[i].name >= 0) upload_slot(cpu, i);
        s_sheet_reloaded = 0;
        s_reloads++;
    }
    int slot = s_slot_of[name];
    if (slot < 0) slot = (int)claim_slot(cpu, name, &synced);
    s_slot[slot].used = ++s_tick;

    const uint16_t base = (uint16_t)(slot * 3);
    psx_mod_write_half(rec, base);
    psx_mod_write_half(rec + 2, (uint16_t)(base + 1));
    psx_mod_write_half(rec + 4, (uint16_t)(base + 2));
    func_override_call_original(cpu);
    psx_mod_write_half(rec, c0);
    psx_mod_write_half(rec + 2, c1);
    psx_mod_write_half(rec + 4, c2);
    s_hits++;
    return 1;
}

/* LoadImage(RECT*, data): note uploads that overwrite the glyph sheet. */
static void load_image_entry(CPUState* cpu, uint32_t address)
{
    (void)address;
    const uint32_t r = cpu->gpr[4];
    const uint32_t x = psx_mod_read_half(r), y = psx_mod_read_half(r + 2);
    const uint32_t w = psx_mod_read_half(r + 4), h = psx_mod_read_half(r + 6);
    if (x < SHEET_X + SHEET_W && x + w > SHEET_X && y < SHEET_H && y + h > 0)
        s_sheet_reloaded = 1;
}

static void on_reset(void) { s_ready = 0; }

static int cmd_status(const char* args, char* reply, int cap)
{
    (void)args;
    unsigned resident = 0;
    for (unsigned i = 0; i < ATLAS_SLOTS; ++i) resident += s_slot[i].name >= 0;
    snprintf(reply, (size_t)cap,
             "{\"hits\":%llu,\"misses\":%llu,\"uploads\":%llu,\"reloads\":%llu,\"recovered\":%llu,\"resident\":%u}",
             (unsigned long long)s_hits, (unsigned long long)s_misses,
             (unsigned long long)s_uploads, (unsigned long long)s_reloads,
             (unsigned long long)s_recovered, resident);
    return 0;
}

/* Prologue of the drawer (addiu sp,-0x60; sw ra,0x5c(sp) in SLPS-00016). */
static const uint32_t k_draw_guard[2] = { DRAW_GUARD };

PSX_MOD_CONSTRUCTOR(pp95_register_english_names)
{
    (void)psx_mod_register_function_override(PP95_PLUGIN_ID ":names", NAME_DRAW,
                                             name_draw, k_draw_guard, 2, FO_CREDIT_SELF);
    /* These callbacks are found by the exact plugin id the package names; a
     * suffixed id would register but never run. */
    (void)psx_mod_register_function_entry_plugin(PP95_PLUGIN_ID, LOAD_IMAGE,
                                                 load_image_entry);
    /* Host atlas bookkeeping does not survive a reset (start again, and the
     * next names drawn rebuild it) or a restored state (read back from VRAM). */
    (void)psx_mod_register_session_reset_plugin(PP95_PLUGIN_ID, on_reset);
    (void)psx_mod_register_savestate_plugin(PP95_PLUGIN_ID, on_savestate);
    (void)psx_mod_register_command("pp95_names", cmd_status);
}
