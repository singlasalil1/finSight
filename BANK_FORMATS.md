# Supported Bank Statement Formats

FinSight supports PDF and CSV bank statements from major Indian banks. Here's what you need to know:

## Supported Banks (PDF)

### ICICI Bank
- **Format**: Tabular with columns: Date | Description | Debit | Credit | Balance
- **Date Format**: DD-MM-YYYY or DD/MM/YYYY
- **Auto-detected**: Yes

### HDFC Bank
- **Format**: Tabular with columns: Date | Narration | Withdrawal | Deposit | Balance
- **Date Format**: DD-MM-YYYY or DD MMM YYYY
- **Auto-detected**: Yes

### State Bank of India (SBI)
- **Format**: Tabular with columns: Date | Description | Debit | Credit | Balance
- **Date Format**: DD-MM-YYYY
- **Auto-detected**: Yes

### Axis Bank
- **Format**: Similar to ICICI format
- **Date Format**: DD-MM-YYYY
- **Auto-detected**: Yes

### Kotak Mahindra Bank
- **Format**: Standard tabular format
- **Date Format**: DD-MM-YYYY
- **Auto-detected**: Yes

### Other Banks
- **Generic Parser**: Falls back to intelligent pattern matching
- **Success Rate**: ~80% for standard formats

## CSV Format Requirements

CSV files should contain the following columns (column names are auto-detected):

### Required Columns
1. **Date** (required)
   - Possible names: date, txn date, transaction date, value date
   - Formats supported: DD-MM-YYYY, DD/MM/YYYY, YYYY-MM-DD, MM/DD/YYYY

2. **Description** (required)
   - Possible names: description, narration, particulars, details, remarks
   - Contains transaction details

3. **Amount** (required - one of these patterns)
   - **Option 1**: Separate Debit/Credit columns
     - Debit: debit, withdrawal, paid, dr
     - Credit: credit, deposit, received, cr
   - **Option 2**: Single amount column with +/- values
     - Column name: amount, transaction amount

### Optional Columns
- **Balance**: balance, closing balance, available balance
- **Category**: category, type
- **Reference**: reference, ref no, transaction id

### Sample CSV Format

#### Format 1: Separate Debit/Credit
```csv
Date,Description,Debit,Credit,Balance
01-01-2024,Salary Credit,,50000,50000
02-01-2024,Rent Payment,15000,,35000
03-01-2024,Grocery Shopping,2500,,32500
```

#### Format 2: Single Amount Column
```csv
Date,Description,Amount,Balance
01-01-2024,Salary Credit,50000,50000
02-01-2024,Rent Payment,-15000,35000
03-01-2024,Grocery Shopping,-2500,32500
```

## Transaction Description Patterns

The system extracts person/vendor names from transaction descriptions using these patterns:

### UPI Transactions
- Pattern: `UPI/REF/PERSON NAME/BANK`
- Example: `UPI/123456/JOHN DOE/HDFC`
- Extracted: "John Doe"

### NEFT/IMPS Transfers
- Pattern: `NEFT/REF/PERSON NAME`
- Example: `NEFT/N12345/JANE SMITH`
- Extracted: "Jane Smith"

### Payment Keywords
- Pattern: `Payment to PERSON NAME`
- Example: `Payment to ABC Pvt Ltd`
- Extracted: "ABC Pvt Ltd"

## Tips for Best Results

### PDF Statements
1. ✓ Use original bank statements (not scanned copies)
2. ✓ Ensure text is selectable (not image-based)
3. ✓ Use statements with clear tabular format
4. ✗ Avoid password-protected PDFs
5. ✗ Avoid heavily formatted or multi-column layouts

### CSV Files
1. ✓ Use UTF-8 encoding
2. ✓ Include column headers in first row
3. ✓ Use consistent date format throughout
4. ✓ Ensure amounts are numeric (no currency symbols in cells)
5. ✗ Avoid merged cells or complex formatting

## Troubleshooting

### "No transactions found"
- Check if PDF text is selectable
- Verify CSV has proper column headers
- Ensure date format is recognizable

### "Incorrect amounts"
- Verify amount columns contain only numbers
- Check for currency symbols or text in amount fields
- Ensure debit/credit columns are properly labeled

### "Wrong bank detected"
- For generic formats, bank name will be "UNKNOWN"
- This is normal for non-standard formats
- Parsing will still work

### "Missing person names"
- Person extraction works best with UPI/NEFT transactions
- Regular purchases may not have extractable names
- You can manually group transactions later

## Automatic Categorization

Transactions are auto-categorized based on keywords in the description:

- **Food & Dining**: swiggy, zomato, restaurant, dominos
- **Transportation**: uber, ola, petrol, fastag
- **Shopping**: amazon, flipkart, myntra
- **Bills & Utilities**: electricity, internet, airtel, jio
- **Entertainment**: netflix, prime, hotstar
- **Healthcare**: apollo, 1mg, pharmacy
- And more...

## Testing Your Format

Before uploading large files:
1. Export a small test statement (1-2 months)
2. Upload to FinSight
3. Verify transactions are parsed correctly
4. Check if amounts and dates are accurate
5. Proceed with full statements

## Need Help?

If your bank format is not supported:
1. Export statement as CSV if possible
2. Ensure CSV follows the format guidelines above
3. Check the upload error message for specific issues
4. Refer to the backend logs for detailed parsing errors

## Future Support

We're continuously adding support for more banks. If your bank isn't listed, please:
1. Submit a sample (anonymized) statement
2. We'll add a parser for that format
3. Updates will be released in future versions
