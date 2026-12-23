# From contract terms to the supporting documents to check

In Finora, select **Nguồn dữ liệu** (Data sources) for the store you are working on. Mai and Hà both have access to the Denim Dust Studio repository. When the business owner revokes an accountant’s access, the accountant’s next read request is blocked, including any attempt to download the original.

## Try it with a contract

1. Using accountant Nguyễn Thu Mai’s account, select **Denim Dust Studio** (`MCH-011`), then open **Hợp đồng** (Contracts).
2. Drop the [simulated Shopee appendix](contract-mixed-demo.pdf) into the upload area. There is no need to select a partner, contract code or model. The file contains one page of text and one scanned page in Vietnamese.
3. When the digital copy opens, click a line or table cell to edit it in place. The corresponding area is highlighted on the original PDF. Scroll down to see more. On a phone, tap **Xem bản gốc** (View original) to switch between the two layers. Use **Phóng to** (Zoom in) if the text is small.
4. **Vùng cần rà** (Areas to review) takes you to milestones, figures or areas with suggestions. Check the content highlighted in yellow against the original before applying a suggestion. You can undo changes. Download the TXT file if you need a text copy. Content that could not be reliably matched to a location on the image has a separate input field with a warning.
5. Check the code `CTR-0128`, confirm that you have checked the copy against the original and select **Lưu toàn bộ và chuyển rà soát** (Save all and send for review). If the contract cannot yet be identified, Finora keeps the PDF separately for reference. An unmatched transcription cannot be submitted for approval.
6. Switch to business owner Lê Hà’s account and reopen the contract. Check the transcription as well, then confirm it or give a reason for returning it. Next, open order `ORD-00655` under **Đối soát → Hợp đồng** (Reconciliation → Contracts) to see the evidence. A business owner who helped enter or edit the content cannot approve it.

| Evidence from the sample | How Finora uses it |
|---|---|
| Page 1, Articles 1 and 2 | The reconciliation contact, order code and handoff record help with preparing supporting documents once the dates, codes and quotations have been matched and the procedure checked. |
| Page 2, Article 3 | The handoff milestone requires separate evidence. Early delivery to the customer does not verify the time of handoff to the carrier. |
| Page 2, Article 4 | The duration and triggering event can be read. Independent confirmation is required before they can be included in an appendix that takes effect. |

The repository does not automatically change amounts or deadlines in force. Even a passage that has been read successfully may be for reference only. If clauses conflict, the relevant guidance is suspended until the conflict is resolved. If the checks establish sufficient evidence, an authorised user can draw up an appendix from the case and submit it for approval.

**Try a document with a different layout.** [iLAW’s public freight forwarding contract template](https://i-law.vn/uploads/articles/66525/kd16-hop-dong-dich-vu-giao-nhan-1553156949.pdf) has seven pages. The signing parties have not been filled in. The test version read the text and left the document unmatched. This is a layout test. It does not imply that the business signed that template.

**Partner guidance.** Open **Tra cứu chính sách đối tác** (Look up partner policies), select a contract with GHN or GHTK as the partner, then select an official source. The result includes a URL, an excerpt and a content verification marker. Configured URLs include [GHN terms of use](https://ghn.vn/pages/dieu-khoan-su-dung-ghn), [GHN compensation policy](https://ghn.vn/pages/chinh-sach-boi-thuong-cua-ghn-moi) and [GHTK FAQs](https://ghtk.vn/hoi-dap/). The system does not send store or contract information to these sites.

## Try it with a spreadsheet

Select **Dữ liệu** (Data), then drop in an [Excel or CSV file](../merchant-import/README.md). The orders table summarises each order for the period. Search for `ORD-00373` to check an order with two transactions. Click the row to view each supporting document. Unverified differences are shown as a dash. Columns defined by the business are excluded from monetary calculations.

## Host configuration

- From the root directory, install Vietnamese OCR once using `python scripts/setup_policy_ocr.py --install --download`, then run `python scripts/run_services.py`. If OCR is unavailable, the saved copy is retained and the application flags pages it could not read.
- Limits: 2 MB per file uploaded through the interface, 50 PDF pages, 10 pages requiring OCR and 200,000 characters. The repository indexes up to 40 passages per file. Excerpts that exceed the length limit or are suspected of containing personal information may be skipped. Check the original PDF if a clause is missing.
- During an authorised user session, the server processes pages locally. With `FINORA_AI_MODE=live`, `AGENT_MODEL=cx/gpt-6.1-terra`, up to 12 eligible procedures are checked in a single run using generic labels for supporting documents or contacts. Disable this check with `FINORA_POLICY_PROCEDURE_CHECKS=0`. If there is no result, the content has not been automatically verified. Gemini Decision 2 still controls recommendations before signing.
- `FINORA_POLICY_REFRESH_HOURS=24` allows registered URLs to be checked again after every 24 hours of continuous operation. Scheduling is off by default. A new version is required only when the content changes.
- Originals are stored in `var/policy-contracts` or `FINORA_CONTRACTS_DIR`, separated by database and store. The competition version uses simulated accounts and stores files locally. Use only simulated data or public documents. Before accepting real contracts, business verification, a retention policy, repository encryption, access controls and recovery arrangements are required.
