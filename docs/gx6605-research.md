# GX6605/GX6605S firmware analyzer — research notes (2026-12-02)

Goal (user request via MF.GX screenshot): browser-side analyzer/editor for GX6605/S soft .bin
(sections + CRC, ID search + firmware compare, backgrounds/images, device screens,
signal screen/templates, screen/info layouts, kernel texts, device IDs, SPHE detector,
extra tools, system change, verify & save). Ship analyzer first, editor later.

## Key findings
- USB update/soft files are NOT one blob: tools like GX6605S Multi Toolbox / Multi Tool split them
  into named sections: boot.bin, logo.bin, table.bin, data.bin, kernel.bin, root.bin, info.bin.
  (reverseengineering.stackexchange Q21298/Q25907)
- kernel.bin is LZMA-compressed. Browser DecompressionStream has no LZMA -> vendor a small JS
  LZMA decoder (e.g. lzma_js ~30KB min) when we get to kernel texts.
- Boot/flash images: magic aa55aa55 at offset 0 or 0x100 (RalphTamer/gx6605s-emu, starsat_emu/firmware.py).
- CramFS images inside the dump: magic 45 3d cd 28, "Compressed ROMFS" at +16, u32 size at +4,
  stored CRC32 at +32 (zero the 4 bytes before computing zlib crc32). Same source.
- OSD/theme assets live in CramFS theme/bmp.bin; pixel formats ARGB8888 / RGB565 / indexed
  (emu video.py/graphics.py, tools/build_clean_ui_firmware.py unpacks+restyles 29 UI assets and
  recomputes CramFS CRC32 — good reference for the editor phase).
- gx6605s-emu repo: https://github.com/RalphTamer/gx6605s-emu (firmware.py, tools/serial_flash_dump.py,
  tools/build_clean_ui_firmware.py — best public code references).
- Other links: matu6968/libre-gxdl (downloader protocol), trackandplay.com GX6605S boot logo changer,
  dwdvb.com GX6605S multi tool, t2-iptv.net unpacking article (RU).

## Plan (progressive, all client-side JS)
1. Analyzer v1: detect file type (aa55aa55 dump vs sectioned update), split sections, show
   name/offset/size + CRC status per section (verify CRC algorithm against a real sample file —
   NEED a real GX6605 soft .bin sample: ask Ahmed for one via WhatsApp, or grab a public firmware).
2. SPHE/ID detection: scan for known ID strings/markers (needs samples to learn patterns).
3. Images: locate logo + theme assets (CramFS theme/bmp.bin), decode ARGB8888/RGB565 to PNG preview.
4. Kernel texts: LZMA-decompress kernel.bin, extract UTF-16/GBK/Arabic strings.
5. Compare two firmwares (byte/section diff). Save/export modified bin (editor phase, CRC fixup).
