// power_query.m: Power Query (M) for the Quillfern Home BI report. One query per block.
// In Power BI Desktop: Home > Transform data > New Source > Blank Query > Advanced Editor, paste ONE block
// (from its banner line down to the next banner), then rename the query to the name in the banner.
// Create FolderPath first: every other query reads it. To refresh from a new folder, change only FolderPath.
// Types use the en-US culture so dates and decimals parse the same on any machine. Empty cells become null.


// ===== FolderPath  (Home > Manage Parameters > New Parameter: Name FolderPath, Type Text, Current Value below)
// Replace C:\path\to\powerbi\data\ with the full path of your powerbi\data folder (keep the final backslash):
"C:\path\to\powerbi\data\" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]


// ===== dim_date  (Table tools > Mark as date table > Date column = date)
let
    Source = Csv.Document(File.Contents(Text.TrimEnd(FolderPath, "\") & "\dim_date.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Blanks, {
        {"date_key", Int64.Type}, {"date", type date}, {"year", Int64.Type}, {"quarter", Int64.Type},
        {"month_number", Int64.Type}, {"month_name", type text}, {"year_month", type text}, {"days_in_month", Int64.Type},
        {"month_end_flag", Int64.Type}}, "en-US")
in
    Typed


// ===== dim_product
let
    Source = Csv.Document(File.Contents(Text.TrimEnd(FolderPath, "\") & "\dim_product.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Blanks, {
        {"product_key", Int64.Type}, {"sku", type text}, {"product_name", type text}, {"category", type text},
        {"unit_cost", type number}, {"active_flag", Int64.Type}}, "en-US")
in
    Typed


// ===== dim_channel
let
    Source = Csv.Document(File.Contents(Text.TrimEnd(FolderPath, "\") & "\dim_channel.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Blanks, {
        {"channel_key", Int64.Type}, {"channel_name", type text}}, "en-US")
in
    Typed


// ===== dim_warehouse
let
    Source = Csv.Document(File.Contents(Text.TrimEnd(FolderPath, "\") & "\dim_warehouse.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Blanks, {
        {"warehouse_key", Int64.Type}, {"warehouse_name", type text}}, "en-US")
in
    Typed


// ===== dim_account
let
    Source = Csv.Document(File.Contents(Text.TrimEnd(FolderPath, "\") & "\dim_account.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Blanks, {
        {"account_key", Int64.Type}, {"account_code", Int64.Type}, {"account_name", type text}, {"account_group", type text}}, "en-US")
in
    Typed


// ===== dim_cost_center
let
    Source = Csv.Document(File.Contents(Text.TrimEnd(FolderPath, "\") & "\dim_cost_center.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Blanks, {
        {"cost_center_key", Int64.Type}, {"cost_center_name", type text}, {"cost_center_type", type text}, {"linked_channel_key", Int64.Type},
        {"linked_warehouse_key", Int64.Type}}, "en-US")
in
    Typed


// ===== dim_customer
let
    Source = Csv.Document(File.Contents(Text.TrimEnd(FolderPath, "\") & "\dim_customer.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Blanks, {
        {"customer_key", Int64.Type}, {"customer_id", type text}, {"segment", type text}}, "en-US")
in
    Typed


// ===== fact_sales  (one row per cleaned order line; returns are negative quantities)
let
    Source = Csv.Document(File.Contents(Text.TrimEnd(FolderPath, "\") & "\fact_sales.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Blanks, {
        {"date_key", Int64.Type}, {"product_key", Int64.Type}, {"channel_key", Int64.Type}, {"warehouse_key", Int64.Type},
        {"customer_key", Int64.Type}, {"order_id", type text}, {"line_no", Int64.Type}, {"quantity", Int64.Type},
        {"unit_price", type number}, {"discount_rate", type number}, {"net_revenue", type number}, {"cogs", type number},
        {"is_return", Int64.Type}}, "en-US")
in
    Typed


// ===== fact_expense
let
    Source = Csv.Document(File.Contents(Text.TrimEnd(FolderPath, "\") & "\fact_expense.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Blanks, {
        {"gl_id", type text}, {"date_key", Int64.Type}, {"account_key", Int64.Type}, {"cost_center_key", Int64.Type},
        {"amount", type number}}, "en-US")
in
    Typed


// ===== fact_budget
let
    Source = Csv.Document(File.Contents(Text.TrimEnd(FolderPath, "\") & "\fact_budget.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Blanks, {
        {"date_key", Int64.Type}, {"account_key", Int64.Type}, {"cost_center_key", Int64.Type}, {"budget_amount", type number}}, "en-US")
in
    Typed


// ===== fact_inventory
let
    Source = Csv.Document(File.Contents(Text.TrimEnd(FolderPath, "\") & "\fact_inventory.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Blanks, {
        {"date_key", Int64.Type}, {"product_key", Int64.Type}, {"warehouse_key", Int64.Type}, {"units_on_hand", Int64.Type},
        {"inventory_value", type number}}, "en-US")
in
    Typed


// ===== security_user_access
let
    Source = Csv.Document(File.Contents(Text.TrimEnd(FolderPath, "\") & "\security_user_access.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Blanks, {
        {"user_upn", type text}, {"role", type text}, {"channel_key", Int64.Type}, {"warehouse_key", Int64.Type}}, "en-US")
in
    Typed


// ===== rejected_rows
let
    Source = Csv.Document(File.Contents(Text.TrimEnd(FolderPath, "\") & "\rejected_rows.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Blanks, {
        {"source_table", type text}, {"source_row_id", Int64.Type}, {"reason", type text}}, "en-US")
in
    Typed
