# Rereading a contract region with Gemma on Cloudflare

On 20 Dec 2026, on page 2 of the [simulated PDF](../examples/policy/contract-mixed-demo.pdf), Tesseract misread “vận chuyển” (transport) as “vận chuyễn” (a misspelling of transport). The [second reader running locally](second-reader.md) and Gemma both read the phrase correctly. **The accountant must still check against the original image.** In the full-page test, Gemma missed or misread the handoff phrase in 6 of 12 images.

## The accountant checks one line

Under **Nguồn dữ liệu → Hợp đồng** (Data sources → Contracts), open the editable version, select a line on the scanned page and look at the highlighted region in the original PDF. If you have permission to send the image of that region externally, click **Đọc vùng qua Cloudflare** (Read region via Cloudflare). Select **Dùng cách đọc Gemma** (Use Gemma's reading) if it is correct, or make the correction yourself and click **Đã kiểm tra vùng này** (Region checked). If OCR misses a line or cuts off any text, review the entire page.

![Page 2 in Edge showing the original image, the selected line and Gemma's reading](screens/cloudflare-ocr-desktop.png)

Two runs in Edge on the same line of the sample PDF returned `disagree` after about **2.77 seconds** and **2.37 seconds**, measured from the click to the interface check. Both left the field being edited unchanged until the user selected Gemma's reading. The system then saved a draft and kept the button for sending it for review disabled while the required confirmations were still incomplete. The comparison window did not overflow horizontally at widths of 390 and 320 px. [View the screenshot at 390 px](screens/cloudflare-ocr-mobile-390.png).

These two runs verified the workflow for one line. They did not measure accuracy across multiple regions, processing time for an entire contract or the error rate after human review.

## Full-page OCR on 16 simulated images

The [benchmark script](../../scripts/benchmark_cloudflare_ocr.py) creates a single-page PDF for each image. Tesseract reads the PDF locally. Gemma receives the exact JPEG embedded in the PDF. Only the benchmark script sends full-page images. The [results data](cloudflare-ocr-results.json) records the score, time and SHA-256 for each image. All 16 hashes matched when the images were regenerated offline. Each image was scored once per reader.

### Two appendices, with six variants per sample

The [print samples](../../scripts/ocr_print_fixtures.py) include a scan, a simulated phone photo, shadow, a reduced-size image, a 3° tilt and a 90° rotation. Eight items are scored on each page: contract ID, effective date, fee rate, amount, transfer schedule, time limit, the point from which the time limit is calculated and the handoff phrase.

| Reading method | Items matched out of 96 | Edits across 7,536 characters | Median time per image |
|---|---:|---:|---:|
| Tesseract | 81 | 110 (1.46%) | 1.79 seconds |
| Tesseract with all [spelling suggestions](../../src/backend/policy_intake/transcription.py) applied | 91 | 79 (1.05%) | Not measured separately |
| Gemma 26B on Cloudflare | 89 | 50 (0.66%) | 6.25 seconds |

The item score only checks whether the expected string appears somewhere on the page. A correct date in another clause can still count. The edit count is the Levenshtein distance after Unicode NFC normalisation, lowercasing and whitespace normalisation. Despite the low overall character error count, Gemma still got the effective date wrong in the `B-sideways` image. The row with suggestions assumes the user accepts every suggestion. The interface lets the user choose.

### Four separate test tables scored by whole row

The [Vietnamese test tables](../../scripts/ocr_holdout.py) test negative numbers, dates with the day and month swapped, Vietnamese diacritics, negative statements and similar-looking numbers. Each data row must retain all values in the correct column order after normalisation and removal of Markdown column separators. Scoring ignores headers and the order of rows. Each recognised row can count only once.

| Table | Tesseract | Gemma 26B |
|---|---:|---:|
| Fee adjustments | 6/6 | 6/6 |
| Old and new conditions, including “hoàn” (refund) and “hoãn” (postpone) | 0/8 | 8/8 |
| Trace request terms | 8/8 | 8/8 |
| Balance per batch | 0/8 | 8/8 |
| **Total** | **14/30** | **30/30** |

Spelling suggestions left the score unchanged at 14/30 rows. The median time per table was 2.64 seconds for Tesseract and 6.12 seconds for Gemma. A row can fail if values are assigned to the wrong columns, even if every character is correct. **The 30/30 result applies only to these four simulated tables.** Customer contracts, handwriting and matching cell coordinates when running OCR through the interface have not been evaluated.

## Conditions for sending images and handling errors

- The server requires `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN` and `GEMMA_MODEL_ID=@cf/google/gemma-4-26b-a4b-it`. Once these are configured, leaving `FINORA_OCR_CLOUDFLARE` blank or setting it to `1` enables region OCR. Set it to `0` to disable it. Keep the key on the server. See [Cloudflare's model documentation](https://developers.cloudflare.com/workers-ai/models/gemma-4-26b-a4b-it/).
- The [comparison API](../submission/api-spec.md#policy-sources-for-a-store) checks permissions, the store, the finalised copy, the version and the SHA-256 hash. The server takes the region coordinates from the saved copy, crops the image itself and sends only the region's JPEG image with fixed instructions. It does not send the full PDF, the transcription or the expected answer. The result does not automatically confirm the reading, edit the contract or change the fee schedule or time limits.
- The [filter](../../src/backend/policy_intake/cloudflare_ocr.py) checks the saved text and the returned result. It blocks some indicators of personal information, unexpected instructions, content spanning multiple lines and content longer than 1,600 characters. **The image may still contain sensitive information that OCR misses.** Use this feature only if you have permission to send that image to Cloudflare. Otherwise, review it locally against the original PDF.
- Each process handles at most two region OCR requests at a time. Requests have a 15-second timeout and a maximum of 512 output tokens. No reading is offered if the reader is busy, returns an error, or sends a response that exceeds 512,000 bytes or is truncated. The [API tests](../../tests/backend/api/test_policy_originals.py) and [reader tests](../../tests/backend/unit/test_cloudflare_ocr.py) use simulated responses and cover cases where permissions are lost partway through or the PDF is replaced.

## Rerunning the benchmark

Read the [saved JSON](cloudflare-ocr-results.json) to view the results offline. If you have permission to call the service, use an environment with Vietnamese OCR, Pillow, OpenCV, NumPy, RapidFuzz and the Times New Roman and Arial fonts installed. Run `python -B scripts/benchmark_cloudflare_ocr.py --live` from the project directory. This command sends 16 simulated images to Cloudflare, may incur charges and writes new results to `.cache/cloudflare-ocr/results.json`. Compare hashes before comparing scores if you change the fonts or image rendering libraries.
