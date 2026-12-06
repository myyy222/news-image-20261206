// news-image-20261206 entry (Node 22, standard library only).
// The entry is a finished front page: "THE WORLD IN ONE DAY — Sunday, 6 December 2026".
// It sums up that day's world news: Nidal Hasan is executed by firing squad at
// Fort Hood (first US military execution since 1961), the Reko Diq mine siege
// ends in Pakistan, a tunnel fire kills 26 in Fujian, Nvidia misses its 10-Q
// filing deadline, and Reuters reports China fired a weapon from orbit, plus a
// markets strip and a ticker of the day's other stories (TSMC's Arizona fab,
// Gaza storm, Gambia vote, Mangione, Russian war dead). The image is composed
// in the repository (entry.png, a real PNG) and this program copies it to the
// output directory. It runs with no network and writes the same bytes on every run.
// Every string was measured with PIL before composing: the lead fits on one line,
// the two-column heads break on balanced lines, nothing is truncated.
//
// Run it outside the grader with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync } from 'node:fs';
import { closeSync, fstatSync, openSync, readSync } from 'node:fs';
import { join } from 'node:path';

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const src = new URL('./entry.png', import.meta.url);

// Warn on stderr when the picture is past the gate's limits (the gate itself refuses
// it, not this program): at most 1 MiB and at most 1024 by 1024 pixels. The warnings
// come first, so a picture the gate would refuse is never silently left behind in
// the output directory.
for (const line of gateWarnings(src)) console.error(line);
mkdirSync(outDir, { recursive: true });
copyFileSync(src, join(outDir, 'entry.png'));

/** One warning per gate limit the picture at `file` breaks, or none when it is inside them. */
function gateWarnings(file: URL): string[] {
  const fd = openSync(file, 'r');
  let bytes: number;
  let head: Buffer;
  try {
    bytes = fstatSync(fd).size;
    // Headers live in the first bytes: a PNG IHDR is inside the first 24, a JPEG
    // SOF almost always inside the first few KiB. 64 KiB is ample; never read more.
    head = readFully(fd, Math.min(bytes, 65536));
  } finally {
    closeSync(fd);
  }
  const found: string[] = [];
  if (bytes > 1048576) found.push(`picture cap: entry.png is ${bytes.toLocaleString('en-US')} bytes (max 1,048,576)`);
  const size = pictureSize(head);
  if (size === null) {
    found.push('picture: entry.png is neither a PNG nor a JPEG whose size can be read');
  } else if (size.width > 1024 || size.height > 1024) {
    found.push(`picture cap: entry.png is ${size.width}x${size.height} pixels (max 1024x1024)`);
  }
  return found;
}

/** Read up to `count` bytes from `fd`, looping over short reads, starting at offset 0. */
function readFully(fd: number, count: number): Buffer {
  const buf = Buffer.alloc(count);
  let done = 0;
  while (done < count) {
    const n = readSync(fd, buf, done, count - done, done);
    if (n === 0) break;
    done += n;
  }
  return buf.subarray(0, done);
}

/** Width and height from a PNG IHDR or a JPEG frame header, or null when it is neither. */
function pictureSize(b: Uint8Array): { width: number; height: number } | null {
  const u16 = (at: number): number => (b[at]! << 8) | b[at + 1]!;
  const u32 = (at: number): number => ((b[at]! << 24) | (b[at + 1]! << 16) | (b[at + 2]! << 8) | b[at + 3]!) >>> 0;
  const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  const ihdr = b[12] === 0x49 && b[13] === 0x48 && b[14] === 0x44 && b[15] === 0x52;
  if (b.length >= 24 && pngMagic.every((v, i) => b[i] === v) && ihdr) {
    return { width: u32(16), height: u32(20) };
  }
  if (b.length < 3 || b[0] !== 0xff || b[1] !== 0xd8 || b[2] !== 0xff) return null;
  let at = 2;
  while (at + 9 <= b.length && b[at] === 0xff) {
    const m = b[at + 1]!;
    if (m === 0xff) at += 1;
    else if (m === 0x01 || (m >= 0xd0 && m <= 0xd8)) at += 2;
    else if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) return { width: u16(at + 7), height: u16(at + 5) };
    else if (m === 0xd9 || m === 0xda) return null;
    else {
      // A segment length under 2 is malformed: bail out instead of stepping
      // through the file two bytes at a time on garbage.
      const len = u16(at + 2);
      if (len < 2) return null;
      at += 2 + len;
    }
  }
  return null;
}
