# Importing reconciliation data into Finora

This file set is for testing with the demo store **Denim Dust Studio (`MCH-011`)** and a cut-off date of **2 Dec 2026**. Document IDs have the prefix `DEMO` and all transactions in the sample set are simulated. Use a separate demo instance to test the import. When using actual store records, keep the header row and replace all sample rows with data exported from the store’s sources.

## Download files

Choose one format for each source. Both formats contain the same data. The figures in the “Rows” column count data rows only, excluding the header.

| Source type in Finora | Excel | CSV UTF-8 | Rows | IDs used for matching |
| --- | --- | --- | ---: | --- |
| Sales orders | [Excel](xlsx/sales_orders.xlsx) | [CSV](csv/sales_orders.csv) | 3 | `order_id` is the internal order ID. `channel_order_ref` is the order ID on the marketplace or sales channel. |
| Payment transactions | [Excel](xlsx/payments.xlsx) | [CSV](csv/payments.csv) | 3 | Use the `order_id` and `channel_code` from the sales order. Keep the `provider_txn_id` issued by the partner for matching against the payout statement. |
| Cash on delivery (COD) shipments | [Excel](xlsx/cod_shipments.xlsx) | [CSV](csv/cod_shipments.csv) | 1 | Use the `order_id` from the sales order. `carrier` is the carrier code and `tracking_no` is the tracking number. |
| Settlement batches | [Excel](xlsx/settlements.xlsx) | [CSV](csv/settlements.csv) | 1 | Keep the `settlement_id` and `bank_reference` from the payout report. |
| Marketplace and payment gateway payout statement lines | [Excel](xlsx/settlement_lines.xlsx) | [CSV](csv/settlement_lines.csv) | 3 | Use the batch’s `settlement_id`. Keep the partner’s transaction ID or the channel order ID so Finora can identify the order. |
| Bank statements | [Excel](xlsx/bank_statement.xlsx) | [CSV](csv/bank_statement.csv) | 1 | For payments received in batches, the `end_to_end_id` on the bank statement matches the batch’s `bank_reference`. Keep `bank_ref` as the original reference for the bank statement line. |
| Accounts receivable subledger | [Excel](xlsx/ar_subledger.xlsx) | [CSV](csv/ar_subledger.csv) | 3 | Each combination of store ID and order ID has one row showing the balance as at `updated_at`. |
| Cash counts | [Excel](xlsx/cash_drawer_daily.xlsx) | [CSV](csv/cash_drawer_daily.csv) | 1 | Each combination of store ID and trading date has one cash count row. |

## Preparing the store’s files

- Use Excel `.xlsx` or UTF-8-encoded CSV files. If Excel displays only one column when opening a CSV file, import it via **Dữ liệu → Từ văn bản/CSV** (Data → From Text/CSV), select UTF-8 and use `;` as the delimiter. Keep ID columns in text format to preserve any leading 0. Use the first row as the only header row. In Excel, paste formula results as values before uploading.
- Enter monetary amounts as whole numbers in VND, such as `396000`. On bank statements, use positive amounts for credits and negative amounts for debits. On payout statements, use positive amounts for additions and negative amounts for deductions. For cash counts, enter the actual count minus the expected amount in `variance_vnd`. Optional cells may be left blank if the supporting documents lack the information, whereas `0` is a confirmed value.
- Use `YYYY-MM-DD` for dates and `YYYY-MM-DDTHH:mm:ss` for timestamps, for example `2026-12-01T16:00:00`. Finora uses Vietnam time if the file does not specify a time zone. The upload automatically retains the store’s current cut-off date. Documents already issued and events that have already occurred must be dated no later than the cut-off. Expected dates such as `expected_remit_date` may fall after the cut-off date.
- Keep the store IDs, channel codes and partner codes currently used in Finora. For sales orders, use `VND` and one of the following statuses: `delivered`, `cancelled`, `in_transit` or `returned`. Record the sales value (`gmv_vnd`), the amount payable by the customer (`customer_payable_vnd`) and the basis for calculating fees (`seller_basis_vnd`) separately. These three amounts happen to be equal in the sample set.
- Supported payment methods are `CASH`, `COD`, `VIETQR`, `TRANSFER`, `QR_GATEWAY`, `ESCROW`, `CARD`, `EWALLET`. Payment statuses are `success`, `collected_by_carrier`, `failed`, `pending`, `held` or `partial`. For shipments, use `pending` when COD remittance is pending and `remitted` once the funds have been remitted.
- Prepare the sales order file alongside the payment transaction, shipment and receivables files if the corresponding orders are not yet in Finora. Likewise, prepare both the settlement batch and the payout statement lines if the batch is not yet in Finora. Remove buyer names, phone numbers, email addresses and account details from reconciliation files.

## Importing files on the accounting screen

1. Select the store and open **Nguồn dữ liệu → Dữ liệu** (Data sources → Data). Drop in an Excel or CSV file. The system automatically detects the table type and matches the columns. Each file uploaded through this screen is limited to 2 MB, 10,000 data rows and 128 columns. These are the processing limits of the competition version. Businesses can use different columns.
2. Use one header row. Names such as `Mã đơn` (Order ID), `Mã đơn hàng` (Order ID) and `Order ID` can all refer to the order ID. Do not use two columns for the same required field. Files containing IDs for other stores are rejected.
3. Finora retains the values in custom columns for reference. Files missing a store ID or a required field, or not yet matched to a source type, are not automatically imported into the reconciliation period. The system adds only new rows that have passed validation, skips duplicates and blocks changes to recorded values.
4. Check **Đối chiếu từng đơn** (Match by order) and select a row to view the supporting documents. Adding a file does not confirm that the source has exported all data for the period.

## Two common scenarios

- **The bank statement has separate credit and debit columns.** Both columns are required in place of a single signed amount column. Each row has a positive amount on one side. The other side is blank or 0.
- **The accountant has understated fees.** Review the proposed adjustment in the reconciliation case. If there is sufficient evidence and the case falls within the scope of the demo, a new closing version can be issued from the stored data after two rounds of signing. There is no need to edit and re-upload the Excel file.
