/*
 * cwscan.c - shared C masking kernel for the rocqwash scan family
 * (S-1 of the 20261225 C/C++ rewrite maturity assessment; the kernel is
 * the measured 65-80x hotspot, scan/mac_stmt_scan.py strip_comments_strings
 * at 3.8-5.42 MB/s pure Python).
 *
 * Precisely replicates the two standing reference state machines, derived
 * 1:1 from the sources (the assessment's paraphrase carried two
 * inaccuracies; the sources are the truth):
 *
 *   flavor "mss" - scan/mac_stmt_scan.py:104 strip_comments_strings:
 *     nested comments via a depth counter ("(*" increments, "*)"
 *     decrements, "(*" tested before "*)"); a string runs from its
 *     opening quote to the next quote with NO backslash semantics
 *     whatsoever; unclosed comment/string at EOF is tolerated
 *     silently (the loop just ends); every masked code point becomes
 *     one space, '\n' is preserved, so line numbers survive.
 *
 *   flavor "msn" - names/mac_stmt_names.py:60 strip_comments_strings:
 *     same nested-comment machine; inside a string a quote closes it
 *     unless the immediately preceding code point is '\' (a
 *     single-character lookback - "...\\\"" - a double backslash does
 *     NOT re-arm the escape, replicated verbatim); an unclosed comment
 *     or string at EOF is fail-loud on the reference face (SystemExit)
 *     - here it is reported through the err out-param and the bridge
 *     raises.
 *
 * Byte-vs-code-point equivalence (why a byte machine matches the
 * decoded-Python references exactly):
 *   - in a mask region the references emit one space per code point; a
 *     UTF-8 multi-byte code point's lead byte emits the space and its
 *     continuation bytes (0b10xxxxxx) emit nothing, so the C output
 *     decodes to the identical string;
 *   - '\n' (0x0A) is never a continuation byte;
 *   - the msn lookback compares the previous BYTE with 0x5C; 0x5C is
 *     neither a continuation byte nor a multi-byte lead byte, so the
 *     byte-level comparison equals the code-point-level one;
 *   - every state-transition token ('(', '*', '"', '\') is ASCII and a
 *     multi-byte code point can never straddle a mask boundary.
 *
 * ABI.  Pure C11, no Python.h, caller-allocated output (zero
 * cross-boundary malloc), UTF-8 in / UTF-8 out:
 *
 *   int rw_mss_strip(const char *src, size_t n, char *dst, size_t cap,
 *                    int *err);
 *   int rw_msn_strip(const char *src, size_t n, char *dst, size_t cap,
 *                    int *err);
 *     -> bytes written (always <= n, so cap = n is sufficient), or
 *        -1 (NULL argument) / -2 (cap too small - fail loud, never
 *        truncate); *err = 0 ok | 1 unclosed comment at EOF | 2
 *        unclosed string at EOF.  mss never fails on err (tolerant by
 *        contract); msn's err is fatal on the bridge face.
 *
 *   int rw_strip_version(void);
 *     -> ABI pin 20261225; the bridge refuses a mismatched library
 *        (stale-lib detection, fail loud).
 *
 * Build (see build_native.py - it drives this):
 *   x86_64-w64-mingw32-gcc -O3 -std=c11 -Wall -Wextra -shared
 *     -o libcwscan.dll cwscan.c            (Windows, native, no runtime DLL)
 *   gcc -O3 -std=c11 -Wall -Wextra -shared -fPIC
 *     -o libcwscan.so cwscan.c             (Linux)
 *   cc -O3 -std=c11 -Wall -Wextra -dynamiclib
 *     -o libcwscan.dylib cwscan.c          (macOS)
 */

#include <stddef.h>

#define CWSCAN_ABI_VERSION 20261225

/* UTF-8 continuation byte: 0b10xxxxxx. */
static int cw_is_cont(unsigned char b)
{
    return (b & 0xC0) == 0x80;
}

/*
 * One pass, two states folded into one loop, zero allocation.
 * flavor 0 = mss (no backslash semantics, tolerant), flavor 1 = msn
 * (single-backslash lookback on the closing quote, err is fatal on the
 * bridge face).  Returns bytes written; *err carries the EOF state.
 */
static long cw_strip(const char *src, size_t n, int flavor,
                     char *dst, size_t cap, int *err)
{
    size_t i = 0;
    size_t j = 0;
    int in_comment = 0;
    int in_str = 0;
    long depth = 0;

    *err = 0;
    while (i < n) {
        char c = src[i];
        if (in_comment) {
            if (c == '(' && i + 1 < n && src[i + 1] == '*') {
                depth++;
                if (j + 2 > cap) { *err = 3; return -2; }
                dst[j] = ' '; dst[j + 1] = ' '; j += 2;
                i += 2;
            } else if (c == '*' && i + 1 < n && src[i + 1] == ')') {
                depth--;
                if (j + 2 > cap) { *err = 3; return -2; }
                dst[j] = ' '; dst[j + 1] = ' '; j += 2;
                i += 2;
                if (depth == 0)
                    in_comment = 0;
            } else if (c == '\n') {
                if (j + 1 > cap) { *err = 3; return -2; }
                dst[j++] = '\n'; i++;
            } else if (cw_is_cont((unsigned char)c)) {
                /* continuation byte of a code point whose lead byte
                 * already emitted its space */
                i++;
            } else {
                if (j + 1 > cap) { *err = 3; return -2; }
                dst[j++] = ' '; i++;
            }
        } else if (in_str) {
            if (c == '"'
                && !(flavor == 1 && i > 0 && src[i - 1] == '\\')) {
                in_str = 0;
                if (j + 1 > cap) { *err = 3; return -2; }
                dst[j++] = ' '; i++;
            } else if (c == '\n') {
                if (j + 1 > cap) { *err = 3; return -2; }
                dst[j++] = '\n'; i++;
            } else if (cw_is_cont((unsigned char)c)) {
                i++;
            } else {
                if (j + 1 > cap) { *err = 3; return -2; }
                dst[j++] = ' '; i++;
            }
        } else if (c == '(' && i + 1 < n && src[i + 1] == '*') {
            in_comment = 1;
            depth = 1;
            if (j + 2 > cap) { *err = 3; return -2; }
            dst[j] = ' '; dst[j + 1] = ' '; j += 2;
            i += 2;
        } else if (c == '"') {
            in_str = 1;
            if (j + 1 > cap) { *err = 3; return -2; }
            dst[j++] = ' '; i++;
        } else {
            if (j + 1 > cap) { *err = 3; return -2; }
            dst[j++] = c; i++;
        }
    }
    if (in_comment)
        *err = 1;
    else if (in_str)
        *err = 2;
    return (long)j;
}

static int cw_strip_check(const char *src, size_t n, char *dst,
                          size_t cap, int *err)
{
    if (!src || !dst || !err)
        return -1;
    if (cap < n)
        return -2;
    return 0;
}

int rw_mss_strip(const char *src, size_t n, char *dst, size_t cap, int *err)
{
    int pre = cw_strip_check(src, n, dst, cap, err);
    if (pre != 0)
        return pre;
    return (int)cw_strip(src, n, 0, dst, cap, err);
}

int rw_msn_strip(const char *src, size_t n, char *dst, size_t cap, int *err)
{
    int pre = cw_strip_check(src, n, dst, cap, err);
    if (pre != 0)
        return pre;
    return (int)cw_strip(src, n, 1, dst, cap, err);
}

int rw_strip_version(void)
{
    return CWSCAN_ABI_VERSION;
}
