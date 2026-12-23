# Two independent reads of text regions on a scanned contract

On 20 Dec 2026, both OCR engines read all 19 regions on the scanned page of the [simulated contract](../examples/policy/contract-mixed-demo.pdf). **The results agreed in 12 regions and differed in 7**. Where the results differ, the accountant needs to check the original image. The second result also contains errors.

## What the two readers see

The [primary reader](../../src/backend/policy_catalog/pdf_reader.py) runs Vietnamese Tesseract on the scanned page. The [second reader](../../src/backend/policy_intake/second_reader.py) uses a CPU-based ONNX version of [PP-OCRv5 with additional training for Vietnamese](https://huggingface.co/dekthedev/PP-OCRv5-mobile-rec-vi-synth-RK3588). Each reader recognises characters independently. The second process receives the original PDF, page number and coordinates. It renders the page, crops each region and reads it from the pixels. Tesseract results, word suggestions, corrected text and login credentials are not passed to this process. The contract is not sent over the network.

Both reads use the coordinates supplied by the initial step. If that step misses a line entirely or cuts off some of its text, the problem may go undetected. Rotated lines, handwriting, overly long regions and blurred images still need to be checked against the original PDF. Accuracy on customer contracts has not been measured.

## Visual check of page 2

| Location | Tesseract | PP-OCRv5 | What the PDF shows |
| --- | --- | --- | --- |
| Top left | RECONCILIATION TEMPLATE | RECONCILIATION TEMPLATE | RECONCILIATION TEMPLATE |
| Top right | GIẢLẬP s 02/02 | GIẢ LẬP • 02/02 | GIẢ LẬP • 02 / 02 |
| Contract title | HỢP ĐÒNG | HỢP ĐỒNG | HỢP ĐỒNG |
| Store name | Denim DustStudo | Denim Dust Studio | Denim Dust Studio |
| Two column separators | `/ˆ` and `/` | `\|` and `\|` | Two `/` characters |
| Article 3 | vận chuyễn | vận chuyển | vận chuyển |

The top-right header region shows that both reads can be wrong at the same time. The two separators also show the risk of taking all the text from the second reader. The date `2026-09-01` appears twice at different coordinates and was read correctly both times. The second read took about 1.94 seconds for this page, including process startup and model loading. This was observed on one Windows machine running Python 3.13. Timing with multiple concurrent users has not been measured.

## Independent test of amounts and conditions

The [test](../../tests/backend/policy_catalog/test_second_reader.py) creates an image-based PDF from seven known strings in 40-point Arial on a 1,200 × 1,600 pixel canvas. The strings include a fee of VND 12,000, the code CTR-0033, an effective date, a 2.5% discount, a condition of no more than 15 days, a balance of VND 3,000,000 and a dispute deadline. Each line is compared verbatim, including diacritics, digits and punctuation.

Tesseract read 6/7 lines correctly. One line had a diacritic error in “chuyển” (transfer). PP-OCRv5 read 7/7 lines correctly using the same coordinates. These results apply only to this simulated printout. The agreement rate between the two readers on the sample page and the number of lines matching the reference text on the printout are separate measures.

In the sample-page test, the input text to the review function was deliberately changed to contain an incorrect date. The results still matched both dates in the image. Other tests cover incorrect coordinates, a missing model, a corrupt file of the correct size, timeouts and results missing for some positions.

## Install once and rerun

From the project directory, use the same Python environment that runs the service.

```powershell
python -B scripts/setup_policy_ocr.py --install --download
python -B scripts/setup_second_ocr.py --install --download
python -B scripts/setup_second_ocr.py
python -B -m pytest -q -s tests/backend/policy_catalog/test_second_reader.py
```

If the dependencies are already installed and an offline installation is needed, use `python -B scripts/setup_second_ocr.py --source D:\Models\ocr-vi`. The source directory must contain `ppocrv5_vi_rec.onnx` and `vi_dict.txt` from the [pinned version](https://huggingface.co/dekthedev/PP-OCRv5-mobile-rec-vi-synth-RK3588/tree/6bf8e49a3e20eefc3b1f719b49038d22cba57706). The installer verifies the size and SHA-256 hash of both files before replacing the old versions. The default location is `~/.cache/finora/PP-OCRv5-mobile-rec-vi-synth-RK3588`. Set `FINORA_SECOND_OCR_DIR` if the service account uses a different directory. Finora does not download the model while processing documents.

The two tests that use the actual model are reported as skipped if the model is missing. The printout test requires Arial. On the test machine, all four tests ran and passed both in the default environment and with the dependencies in `var/policy-ocr/deps`.

## When results are unavailable

Each region keeps its position in the list. A region is marked as missing a result if it has no coordinates, is too small, is wider than 2,048 pixels after resizing to a height of 48 pixels, or has an average score below 0.60. The score is only used to filter out weak reads. Do not use it to verify figures.

Each run processes at most one page from a PDF limited to 2 MB and 50 pages, with a maximum of 12 million pixels and 600 regions. Each server process runs at most two reads in parallel. After 10 seconds of image processing, the reader keeps the completed results and leaves the rest blank. After 15 seconds including startup, the process is stopped and the entire run is treated as having no results. For multiple pages, the [review step](../../src/backend/policy_intake/document_review.py) stops starting new runs after 19 seconds. If the model file is incorrect, the reader is missing, no runs are left or the result count does not match, all affected regions must be reviewed visually. Always check amounts, dates and conditions before confirming.
