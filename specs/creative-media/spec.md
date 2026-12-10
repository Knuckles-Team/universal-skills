# US-CREATIVE-MEDIA — Create and manipulate animated GIFs, videos, image conversions

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CREATIVE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/creative-media/`
Part: skills.library — Skill library
Depends-on: FFmpeg, Pillow, image/video processing tools.
Code: `tests/test_creative_media.py`

## User Scenarios & Testing

### User Story 1 - Create GIFs, process images, convert formats, edit video (Priority: P1)

A creative needs to handle creative media workflows including animated GIF creation, image processing/conversion, watermarking, filters, and video manipulation using industry-standard tools like FFmpeg and Pillow.

**Acceptance Scenarios**.

1. **Given** a creative media task, **When** the creative loads creative-media, **Then** it creates optimized animated GIFs (ffmpeg palette generation, 10–24 fps, infinite loop), processes and converts images (PNG/JPG to WebP, content-aware resizing, watermarking, grayscale/blur/sharpen/color correction), and manipulates video (clipping, format conversion, adding text overlays).

## Edge Cases

- GIF creation fails: retry with different palette or fps.
- Image processing fails: check image format and retry.
- Video manipulation fails: check FFmpeg availability and retry.

## Requirements

- **FR-001**: The workflow invokes nine steps. Rows: `US-CREATIVE-MEDIA-R001`, `US-CREATIVE-MEDIA-R001.1` to `.9`.
- **FR-002**: The workflow enforces GIF optimization (palette generation, 10–24 fps). Rows: `US-CREATIVE-MEDIA-R002`.
- **FR-003**: The workflow supports multiple output formats. Rows: `US-CREATIVE-MEDIA-R003`.

## Success Criteria

- **SC-001**: The workflow creates GIFs, processes images, converts formats, and edits video. Rows: `US-CREATIVE-MEDIA-R001.1` through `.9`.
- **SC-002**: GIFs are optimized (palette generation, 10–24 fps). Rows: `US-CREATIVE-MEDIA-R002`.

## Assumptions

- FFmpeg and Pillow are installed and accessible.
- Input images/videos are accessible.

## Why a new spec

No spec owns the creative-media skill that creates and manipulates animated GIFs and videos.

## Scope and interfaces

In scope: the creative-media skill and its nine steps.

Out of scope: the individual images/videos, the FFmpeg/Pillow tools, and the output artifacts.
