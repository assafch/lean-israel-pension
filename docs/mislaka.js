/**
 * Client-side Israeli Pension Clearinghouse (המסלקה הפנסיונית) ZIP & XML Parser.
 * Runs 100% locally in the browser — zero network upload, zero external dependencies.
 * Supports:
 *   - .zip archives from swiftness.co.il (Method 0 Stored & Method 8 Deflate via DecompressionStream)
 *   - Raw .xml files conforming to Capital Market Authority (רשות שוק ההון) ממשק אחזקות
 *   - UTF-8 and Windows-1255 (Hebrew) encodings
 */
(function (global) {
  'use strict';

  // Excess-fee comparison rates. Numbers are unchanged.
  // pensionFund 0.22 = תקרת דמי הניהול בקרנות הנבחרות.
  // managersInsurance 0.50, hishtalmut 0.60, providentFund 0.60, investmentProvident 0.65
  // = ערכי השוואה של הכלי, בלי מקור רשמי.
  const BENCHMARK_FEE_PCT = {
    pensionFund: 0.22,
    managersInsurance: 0.50,
    hishtalmut: 0.60,
    providentFund: 0.60,
    investmentProvident: 0.65,
  };

  // pensionFund 1.00 = תקרת דמי הניהול מההפקדה בקרנות הנבחרות. Other products: no deposit-fee comparison.
  const BENCHMARK_DEPOSIT_FEE_PCT = {
    pensionFund: 1.00,
    managersInsurance: 0.00,
    hishtalmut: 0.00,
    providentFund: 0.00,
    investmentProvident: 0.00,
  };

  const FEE_COMPARE_NOTE_HE = '0.22% = תקרת דמי הניהול בקרנות הנבחרות. 0.50% ו-0.60% הם ערכי השוואה של הכלי, בלי מקור רשמי.';

  const KIND_LABEL_HE = {
    pensionFund: 'קרן פנסיה',
    managersInsurance: 'ביטוח מנהלים',
    hishtalmut: 'קרן השתלמות',
    providentFund: 'קופת גמל',
    investmentProvident: 'גמל להשקעה',
  };

  function decodeBytes(bytes) {
    // Try UTF-8 first; if replacement chars appear and XML declares windows-1255/iso-8859-8, decode as windows-1255
    const utf8 = new TextDecoder('utf-8', { fatal: false }).decode(bytes);
    if (/encoding=["']?(windows-1255|iso-8859-8)/i.test(utf8.slice(0, 300)) || utf8.includes('\uFFFD')) {
      try {
        return new TextDecoder('windows-1255').decode(bytes);
      } catch (_) {
        return utf8;
      }
    }
    return utf8;
  }

  async function inflateRaw(compressedBytes) {
    if (typeof DecompressionStream === 'undefined') {
      throw new Error('הדפדפן אינו תומך ב-DecompressionStream לפתיחת ZIP. חלץ את קבצי ה-XML והעלה אותם ישירות.');
    }
    const ds = new DecompressionStream('deflate-raw');
    const writer = ds.writable.getWriter();
    writer.write(compressedBytes);
    writer.close();
    const out = await new Response(ds.readable).arrayBuffer();
    return new Uint8Array(out);
  }

  /** Extract all .xml files from a ZIP ArrayBuffer using Central Directory headers. */
  async function extractXmlsFromZip(arrayBuffer) {
    const view = new DataView(arrayBuffer);
    const bytes = new Uint8Array(arrayBuffer);
    // Find End of Central Directory (0x06054b50)
    let eocd = -1;
    for (let i = bytes.length - 22; i >= Math.max(0, bytes.length - 65557); i--) {
      if (view.getUint32(i, true) === 0x06054b50) {
        eocd = i;
        break;
      }
    }
    if (eocd === -1) throw new Error('קובץ ה-ZIP אינו תקין (חסר End of Central Directory).');

    const cdCount = view.getUint16(eocd + 10, true);
    let cdOffset = view.getUint32(eocd + 16, true);
    const xmlTexts = [];

    for (let i = 0; i < cdCount; i++) {
      if (view.getUint32(cdOffset, true) !== 0x02014b50) break;
      const method = view.getUint16(cdOffset + 10, true);
      const compSize = view.getUint32(cdOffset + 20, true);
      const nameLen = view.getUint16(cdOffset + 28, true);
      const extraLen = view.getUint16(cdOffset + 30, true);
      const commentLen = view.getUint16(cdOffset + 32, true);
      const localHeaderOffset = view.getUint32(cdOffset + 42, true);
      const fileName = new TextDecoder('utf-8').decode(bytes.subarray(cdOffset + 46, cdOffset + 46 + nameLen));
      cdOffset += 46 + nameLen + extraLen + commentLen;

      if (!/\.xml$/i.test(fileName) || fileName.startsWith('__MACOSX/')) continue;

      const lhNameLen = view.getUint16(localHeaderOffset + 26, true);
      const lhExtraLen = view.getUint16(localHeaderOffset + 28, true);
      const dataStart = localHeaderOffset + 30 + lhNameLen + lhExtraLen;
      const rawData = bytes.subarray(dataStart, dataStart + compSize);

      let contentBytes;
      if (method === 0) {
        contentBytes = rawData;
      } else if (method === 8) {
        contentBytes = await inflateRaw(rawData);
      } else {
        continue;
      }
      xmlTexts.push({ name: fileName, text: decodeBytes(contentBytes) });
    }
    return xmlTexts;
  }

  function firstText(root, tagNames) {
    for (const tag of tagNames) {
      const el = root.getElementsByTagName(tag)[0];
      if (el && el.textContent && el.textContent.trim() !== '') {
        return el.textContent.trim();
      }
    }
    return '';
  }

  function firstNumber(root, tagNames) {
    const raw = firstText(root, tagNames);
    if (!raw) return 0;
    const cleaned = raw.replace(/[,₪\s]/g, '');
    const n = parseFloat(cleaned);
    return Number.isFinite(n) ? n : 0;
  }

  function classifyProduct(code, planName) {
    const name = (planName || '').toLowerCase();
    if (name.includes('השתלמות')) return 'hishtalmut';
    if (name.includes('להשקעה')) return 'investmentProvident';
    if (name.includes('מנהלים') || name.includes('ביטוח חיים')) return 'managersInsurance';
    if (name.includes('פנסיה') || name.includes('מבטחים') || name.includes('מקפת')) return 'pensionFund';
    if (name.includes('גמל')) return 'providentFund';
    switch (String(code).trim()) {
      case '1': return 'pensionFund';
      case '2':
      case '3': return 'managersInsurance';
      case '4': return 'hishtalmut';
      case '6': return 'investmentProvident';
      default:  return 'providentFund';
    }
  }

  function parseAgeFromBirthDate(raw) {
    if (!raw) return null;
    const digits = raw.replace(/\D/g, '');
    let year = 0;
    if (digits.length === 8) {
      const first4 = parseInt(digits.slice(0, 4), 10);
      year = first4 > 1900 && first4 < 2020 ? first4 : parseInt(digits.slice(4, 8), 10);
    }
    if (year > 1920 && year < 2015) {
      const nowYear = new Date().getFullYear();
      return Math.max(18, Math.min(95, nowYear - year));
    }
    return null;
  }

  /** Parse one or more XML strings into a unified portfolio summary. */
  function parseMislakaXmls(xmlEntries) {
    const parser = new DOMParser();
    const holdings = [];
    let detectedAge = null;
    let maxSalary = 0;
    let filesParsed = 0;

    for (const entry of xmlEntries) {
      const doc = parser.parseFromString(entry.text, 'application/xml');
      if (doc.getElementsByTagName('parsererror').length > 0) continue;
      filesParsed++;

      if (!detectedAge) {
        const dob = firstText(doc, ['TAARICH-LEIDA', 'TAARICH_LEIDA', 'BirthDate']);
        detectedAge = parseAgeFromBirthDate(dob);
      }

      const providers = Array.from(doc.getElementsByTagName('YeshutYatzran'));
      const providerNodes = providers.length > 0 ? providers : [doc];

      for (const provNode of providerNodes) {
        const providerName = firstText(provNode, ['SHEM-YATZRAN', 'SHEM-GOUF-MENAHEL', 'SHEM-CHEVRA']) || 'יצרן לא מזוהה';
        let items = Array.from(provNode.getElementsByTagName('Mutzar'));
        if (items.length === 0) items = Array.from(provNode.getElementsByTagName('HeshbonOPolisa'));
        if (items.length === 0) items = Array.from(provNode.getElementsByTagName('Heshbon'));

        for (const item of items) {
          const sugCode = firstText(item, ['SUG-MUTZAR', 'SUG-KUPA', 'SUG-TOCHNIT']);
          const planName = firstText(item, ['SHEM-TOCHNIT', 'SHEM-KUPA', 'SHEM-MASLUL', 'SHEM-MUTZAR']) || 'קופה ללא שם';
          const policyId = firstText(item, ['MISPAR-POLISA-O-HESHBON', 'MISPAR-HESHBON', 'MISPAR-KUPA']) || '—';
          const kind = classifyProduct(sugCode, planName);

          const sal = firstNumber(item, ['SACHAR-KOVEA', 'SACHAR-MEVUTACH', 'MASKORET-KOVEA', 'SACHAR-LE-HAFKADA']);
          if (sal > maxSalary) maxSalary = sal;

          const tagmulim = firstNumber(item, [
            'YITRAT-KASPEY-TAGMULIM', 'YITRA-LELO-PITZUIM', 'YITRAT-TAGMULIM', 'YITRA-LE-KITZBA', 'TOTAL-CHISACHON-MTZBR'
          ]);
          const pitzuim = firstNumber(item, [
            'YITRAT-PITZUIM', 'YITRAT-PITZUIM-LELO-HITBACHENUT', 'YITRAT-PITZUIM-MAAVID-NOCHECHI'
          ]);
          const pitzuimExempt = firstNumber(item, ['SCHUM-PITZUIM-PTURIM']);
          const pitzuimTaxable = firstNumber(item, ['SCHUM-PITZUIM-CHAYAVIM']);

          const accumFeePct = firstNumber(item, [
            'SHIUR-DMEI-NIHUL-TZVIRA', 'DMEI-NIHUL-ME-TZVIRA', 'SHIUR-DMEI-NIHUL-MITZVIRA'
          ]);
          const depositFeePct = firstNumber(item, [
            'SHIUR-DMEI-NIHUL-HAFKADA', 'DMEI-NIHUL-ME-HAFKADA'
          ]);
          const statusRaw = firstText(item, ['STATUS-POLISA-O-CHESHBON', 'STATUS-CHESHBON', 'MATZAV-POLISA']);
          const isDormant = /לא פעיל|מסולק|סגור|2|3/.test(statusRaw) ||
            (kind === 'pensionFund' && accumFeePct >= 0.48 && depositFeePct === 0);

          const totalBal = tagmulim + pitzuim;
          if (totalBal <= 0) continue;

          const bench = BENCHMARK_FEE_PCT[kind] ?? 0.60;
          const benchDeposit = BENCHMARK_DEPOSIT_FEE_PCT[kind] ?? 0.00;
          const annualAccumFee = totalBal * (accumFeePct / 100);
          const estAnnualDeposit = (!isDormant && kind === 'pensionFund' && sal > 0) ? sal * 0.185 * 12 : 0;
          const annualDepositFee = estAnnualDeposit * (depositFeePct / 100);
          const excessAccumFee = accumFeePct > bench ? totalBal * ((accumFeePct - bench) / 100) : 0;
          const excessDepositFee = depositFeePct > benchDeposit ? estAnnualDeposit * ((depositFeePct - benchDeposit) / 100) : 0;
          const excessAnnualFee = excessAccumFee + excessDepositFee;

          // If XML didn't split exempt vs taxable severance, estimate 70% exempt / 30% taxable
          const estExempt = pitzuimExempt > 0 || pitzuimTaxable > 0 ? pitzuimExempt : Math.round(pitzuim * 0.7);
          const estTaxable = pitzuimExempt > 0 || pitzuimTaxable > 0 ? pitzuimTaxable : Math.max(0, pitzuim - estExempt);

          holdings.push({
            provider: providerName,
            planName,
            policyId,
            kind,
            kindLabelHe: KIND_LABEL_HE[kind] || kind,
            savingsBalance: Math.round(tagmulim),
            severanceBalance: Math.round(pitzuim),
            exemptSeverance: Math.round(estExempt),
            taxableSeverance: Math.round(estTaxable),
            totalBalance: Math.round(totalBal),
            accumFeePct,
            depositFeePct,
            benchmarkFeePct: bench,
            benchmarkDepositFeePct: benchDeposit,
            isDormant,
            annualFeeInvoice: Math.round(annualAccumFee + annualDepositFee),
            excessAnnualFee: Math.round(excessAnnualFee),
          });
        }
      }
    }

    const pensionSavings = holdings
      .filter(h => h.kind === 'pensionFund' || h.kind === 'managersInsurance' || h.kind === 'providentFund')
      .reduce((s, h) => s + h.savingsBalance, 0);
    const totalExemptSev = holdings.reduce((s, h) => s + h.exemptSeverance, 0);
    const totalTaxableSev = holdings.reduce((s, h) => s + h.taxableSeverance, 0);
    const totalHishtalmut = holdings
      .filter(h => h.kind === 'hishtalmut')
      .reduce((s, h) => s + h.totalBalance, 0);
    const totalExcessAnnualFee = holdings.reduce((s, h) => s + h.excessAnnualFee, 0);
    const totalAnnualFeeInvoice = holdings.reduce((s, h) => s + h.annualFeeInvoice, 0);
    const dormantHoldings = holdings.filter(h => h.isDormant);
    const dormantCount = dormantHoldings.length;
    const dormantExcessFee = dormantHoldings.reduce((s, h) => s + h.excessAnnualFee, 0);
    // 25-year compound drag of annual excess fees at 5.5% nominal return: FV of annuity
    const compoundDrag25y = totalExcessAnnualFee > 0
      ? Math.round(totalExcessAnnualFee * ((Math.pow(1.055, 25) - 1) / 0.055))
      : 0;

    return {
      filesParsed,
      detectedAge,
      detectedSalary: Math.round(maxSalary),
      holdings,
      totals: {
        pensionSavings,
        exemptSeverance: totalExemptSev,
        taxableSeverance: totalTaxableSev,
        hishtalmut: totalHishtalmut,
        excessAnnualFee: totalExcessAnnualFee,
        annualFeeInvoice: totalAnnualFeeInvoice,
        dormantCount,
        dormantExcessFee,
        compoundDrag25y,
      },
    };
  }

  /** Handle FileList (one or more .zip or .xml files) entirely client-side. */
  async function parseMislakaFiles(fileList) {
    const xmlEntries = [];
    for (const file of Array.from(fileList)) {
      if (/\.zip$/i.test(file.name)) {
        const buf = await file.arrayBuffer();
        const extracted = await extractXmlsFromZip(buf);
        xmlEntries.push(...extracted);
      } else if (/\.xml$/i.test(file.name)) {
        const buf = await file.arrayBuffer();
        xmlEntries.push({ name: file.name, text: decodeBytes(new Uint8Array(buf)) });
      }
    }
    if (xmlEntries.length === 0) {
      throw new Error('לא נמצאו קבצי XML בקובץ שנבחר. העלה קובץ ZIP או XML מהמסלקה הפנסיונית.');
    }
    return parseMislakaXmls(xmlEntries);
  }

  global.MislakaParser = {
    parseMislakaFiles,
    parseMislakaXmls,
    extractXmlsFromZip,
    BENCHMARK_FEE_PCT,
    FEE_COMPARE_NOTE_HE,
  };
})(window);
