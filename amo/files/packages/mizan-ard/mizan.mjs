#!/usr/bin/env node
// ميزان العرض — بيقيس منشور قبل النشر.
// الاستخدام:
//   node mizan.mjs namoudhaj.txt
//   echo "نص المنشور" | node mizan.mjs
//   node mizan.mjs --self-test

import fs from 'node:fs';

export const LIMITS = [
  { name: 'لينكد إن', max: 3000 },
  { name: 'إنستجرام', max: 2200 },
  { name: 'إكس', max: 280 }
];

const FEED_PREVIEW = 120;

export function measure(text) {
  const clean = String(text ?? '');
  const chars = Array.from(clean).length;
  const words = clean.trim() ? clean.trim().split(/\s+/).length : 0;
  const firstLine = (clean.split('\n').find((l) => l.trim()) || '').trim();
  const preview = Array.from(clean.replace(/\s+/g, ' ').trim()).slice(0, FEED_PREVIEW).join('');
  return {
    chars,
    words,
    firstLine,
    firstLineChars: Array.from(firstLine).length,
    preview,
    previewCut: chars > FEED_PREVIEW
  };
}

export function fits(text, max) {
  return Array.from(String(text ?? '')).length <= max;
}

export function trimTo(text, max) {
  const chars = Array.from(String(text ?? ''));
  if (chars.length <= max) return String(text ?? '');
  const cut = chars.slice(0, max).join('');
  const spaceAt = cut.lastIndexOf(' ');
  const kept = spaceAt > max * 0.6 ? cut.slice(0, spaceAt) : cut;
  return kept.trimEnd() + '…';
}

function report(text) {
  const m = measure(text);
  const n = (x) => new Intl.NumberFormat('ar-EG').format(x);
  const lines = [];
  lines.push(`الحروف: ${n(m.chars)} — الكلمات: ${n(m.words)}`);
  lines.push(`أول سطر: ${n(m.firstLineChars)} حرف${m.firstLineChars > 60 ? ' (طويل، ممكن يتقطع في الفيد)' : ''}`);
  lines.push('');
  lines.push('اللي بيظهر قبل «شوف المزيد»:');
  lines.push(`  ${m.preview}${m.previewCut ? '…' : ''}`);
  lines.push('');
  for (const l of LIMITS) {
    const ok = fits(text, l.max);
    lines.push(`${ok ? 'ينفع' : 'طويل'} — ${l.name} (الحد ${n(l.max)} حرف)${ok ? '' : `، الزيادة ${n(m.chars - l.max)} حرف`}`);
  }
  return lines.join('\n');
}

function selfTest() {
  const sample = 'منشور تجريبي';
  const cases = [
    [measure('').chars === 0, 'النص الفاضي'],
    [measure(sample).chars === Array.from(sample).length, 'عدّ الحروف بالعربي'],
    [measure('كلمة كلمة').words === 2, 'عدّ الكلمات'],
    [fits('مرحبا', 5) === true, 'ينفع في الحد'],
    [fits('مرحبا', 4) === false, 'أطول من الحد'],
    [trimTo('كلمة كلمة كلمة', 10).endsWith('…'), 'القص بيحط علامة'],
    [Array.from(trimTo('كلمة كلمة كلمة', 10)).length <= 11, 'القص مش بيتعدى الحد بكتير']
  ];
  let failed = 0;
  for (const [ok, label] of cases) {
    console.log(`${ok ? 'تمام' : 'غلط'} — ${label}`);
    if (!ok) failed++;
  }
  process.exit(failed ? 1 : 0);
}

const args = process.argv.slice(2);
if (args.includes('--self-test')) selfTest();

const maxArg = args.find((a) => a.startsWith('--max='));
const file = args.find((a) => !a.startsWith('--'));

let text = '';
if (file) {
  if (!fs.existsSync(file)) {
    console.error(`مفيش ملف بالاسم ده: ${file}`);
    process.exit(1);
  }
  text = fs.readFileSync(file, 'utf8');
} else {
  text = fs.readFileSync(0, 'utf8');
}

if (!text.trim()) {
  console.error('مفيش نص. اكتب المنشور في ملف أو ابعتيه من الطرفية.');
  process.exit(1);
}

console.log(report(text));

if (maxArg) {
  const max = Number(maxArg.split('=')[1]);
  if (!Number.isFinite(max) || max < 10) {
    console.error('الحد لازم رقم أكبر من ١٠.');
    process.exit(1);
  }
  const ok = fits(text, max);
  console.log('');
  console.log(ok ? `ينفع في حد ${max} حرف.` : `طويل على حد ${max}. النسخة المقطوعة:\n\n${trimTo(text, max)}`);
  if (!ok) process.exit(2);
}
