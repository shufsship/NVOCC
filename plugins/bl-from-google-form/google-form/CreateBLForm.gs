/**
 * Creates the "SHUFS House B/L Request" Google Form and its responses sheet.
 *
 * How to use (one time):
 *   1. Open https://script.google.com and click "New project".
 *   2. Delete the sample code, paste this whole file, click Save.
 *   3. Choose the function "createBLForm" and click Run. Approve the permissions.
 *   4. Open View > Logs (or Execution log): it prints the form link to share
 *      and the responses sheet link to give Claude.
 *
 * Question titles are used by scripts/form_to_bl.py. If you rename a question,
 * update FIELD_MAP in that script too.
 */
function createBLForm() {
  var form = FormApp.create('SHUFS House B/L Request');
  form.setDescription('Shipping instructions for issuing a SHUFS house bill of lading. ' +
    'Write names and addresses exactly as they must appear on the B/L.');
  form.setCollectEmail(true);
  form.setAllowResponseEdits(true);

  // 1. Booking
  form.addSectionHeaderItem().setTitle('Booking');
  form.addMultipleChoiceItem().setTitle('Direction')
    .setChoiceValues(['Export from Indonesia', 'Import to Indonesia', 'Other / cross trade'])
    .setRequired(true);
  form.addTextItem().setTitle('Booking / reference no.').setRequired(true);
  form.addTextItem().setTitle('Consol ref');
  form.addTextItem().setTitle('Master B/L no.');
  form.addTextItem().setTitle('House B/L no. (leave blank to auto-assign)');

  // 2. Parties
  form.addPageBreakItem().setTitle('Parties');
  form.addParagraphTextItem().setTitle('Shipper (name and address)')
    .setHelpText('One line per address line.').setRequired(true);
  form.addParagraphTextItem().setTitle('Consignee (name and address)')
    .setHelpText('Include NPWP / NITKU if the consignee is in Indonesia. "TO ORDER" is allowed.')
    .setRequired(true);
  form.addParagraphTextItem().setTitle('Notify party (name and address)')
    .setHelpText('Leave blank for "SAME AS CONSIGNEE".');
  form.addParagraphTextItem().setTitle('Delivery agent at destination');

  // 3. Routing
  form.addPageBreakItem().setTitle('Vessel and routing');
  form.addTextItem().setTitle('Vessel name').setRequired(true);
  form.addTextItem().setTitle('Voyage no.').setRequired(true);
  form.addTextItem().setTitle('Pre-carriage by');
  form.addTextItem().setTitle('Place of receipt');
  form.addTextItem().setTitle('Port of loading').setHelpText('City, Country').setRequired(true);
  form.addTextItem().setTitle('Port of discharge').setHelpText('City, Country').setRequired(true);
  form.addTextItem().setTitle('Place of delivery');
  form.addTextItem().setTitle('Final destination')
    .setHelpText("For the merchant's reference only.");
  form.addDateItem().setTitle('Shipped on board date');
  form.addTextItem().setTitle('Incoterm').setHelpText('e.g. FOB JAKARTA, CIP KARACHI PORT');
  form.addMultipleChoiceItem().setTitle('Freight terms')
    .setChoiceValues(['FREIGHT PREPAID', 'FREIGHT COLLECT']).setRequired(true);

  // 4. Cargo
  form.addPageBreakItem().setTitle('Cargo');
  form.addParagraphTextItem().setTitle('Marks and numbers')
    .setHelpText('Leave blank for "AS PER SHIPPING MARK".');
  form.addTextItem().setTitle('Cargo summary').setHelpText('e.g. 1 X 20 & 1 X 40HC CONTAINER IN FCL');
  form.addTextItem().setTitle('Total packages').setHelpText('e.g. 71 Pallet(s)').setRequired(true);
  form.addParagraphTextItem().setTitle('Containers')
    .setHelpText('One container per line, separated by | :\n' +
      'CONTAINER NO | SIZE/TYPE | SEAL NO | PACKAGES | GROSS KG | CBM\n' +
      'Example: UETU7096578 | 40HC | EMCS123456 | 54 PALLETS (WITH 2169 BOXES) | 15200.5 | 52.1')
    .setRequired(true);
  form.addParagraphTextItem().setTitle('Description of goods').setRequired(true);
  form.addTextItem().setTitle('HS code(s)');
  form.addTextItem().setTitle('Dangerous goods (IMO class, UN no., flashpoint)')
    .setHelpText('Leave blank if not dangerous goods.');
  form.addTextItem().setTitle('Invoice no(s).');
  form.addTextItem().setTitle('Net weight (kg)');
  form.addTextItem().setTitle('Gross weight (kg)').setRequired(true);
  form.addTextItem().setTitle('Volume (m3)').setRequired(true);
  form.addTextItem().setTitle('Special note (printed in bold)')
    .setHelpText('e.g. ALL WOODEN PACKING TREATED AND CERTIFIED');

  // 5. Export customs (needed later for the CEISA outward manifest)
  form.addPageBreakItem().setTitle('Indonesian export customs (exports only)');
  form.addTextItem().setTitle('PEB no. and date');
  form.addTextItem().setTitle('NPE no. and date');

  // 6. Issue
  form.addPageBreakItem().setTitle('B/L issue');
  form.addTextItem().setTitle('Place of issue').setRequired(true);
  form.addDateItem().setTitle('Date of issue').setRequired(true);
  form.addMultipleChoiceItem().setTitle('Number of originals')
    .setChoiceValues(['03( THREE)', '01( ONE)', 'EXPRESS RELEASE', 'SEAWAY BILL']).setRequired(true);
  form.addParagraphTextItem().setTitle('Remarks')
    .setHelpText('Leave blank for "All the destination charges in consignee account".');

  var ss = SpreadsheetApp.create('SHUFS House B/L Requests (responses)');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());

  Logger.log('Form to share:      ' + form.getPublishedUrl());
  Logger.log('Form editor:        ' + form.getEditUrl());
  Logger.log('Responses sheet:    ' + ss.getUrl());
}
