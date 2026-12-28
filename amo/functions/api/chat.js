// Answers the site's assistant from the offer we actually sell.
// No model call and no invented facts: every number here is an approved one.
// Arabic pages price in EGP; the English page prices in USD.

const WHATSAPP = "https://wa.me/201064723739";
const QUOTE = "https://abd-elaal.nzmly.com/l/amo-agent";

const ANSWERS = {
  ar: {
    month:
      "الشهر بـ3,000 جنيه لأول 3 عملاء (وبعدهم 4,500 جنيه): خطة 30 يوم بترتيب الرسائل، 12 منشور مصمم جاهز للنشر، 4 سكريبتات ريل تصورها بموبايلك، وتعديلين على كل تسليم. التسليم كامل خلال 7 أيام.\n" +
      "بتدفع 1,000 جنيه أول الأسبوع، و2,000 جنيه بعد ما الأسبوع ينزل على صفحتك.",
    trial:
      "أسبوع التجربة بـ1,000 جنيه: 3 منشورات مصممة، سكريبت ريل واحد تصوره بموبايلك، وجدول نشر الأسبوع (إيه اللي ينزل إمتى وليه)، ونبرة الكلام تتظبط لحد ما تبقى صوتك.\n" +
      "الأسبوع في إيدك خلال 3 أيام، والـ1,000 جنيه تتخصم بالكامل من الشهر لو كملت.",
    price:
      "السعر واضح ومكتوب: أسبوع تجربة بـ1,000 جنيه، والشهر بـ3,000 جنيه لأول 3 عملاء (وبعدهم 4,500 جنيه).\n" +
      "الـ1,000 جنيه بتتخصم بالكامل من الشهر لو كملت، والباقي 2,000 جنيه بتدفعه بعد ما الأسبوع ينزل على صفحتك.",
    delivery:
      "أسبوع التجربة في إيدك خلال 3 أيام من ما نستلم معلومات شغلك، والشهر تسليم كامل خلال 7 أيام.",
    services:
      "اللي بتاخده: منشورات مصممة جاهزة للنشر، سكريبتات ريل تصورها بموبايلك، وخطة نشر بترتيب الرسائل ومواعيدها — كلها مبنية من معلوماتك انت: منتجاتك وأسعارك وطريقة شغلك.\n" +
      "إحنا بنكتب ونصمم، وانت اللي بتنشر من حسابك.",
    samples:
      "الريلز اللي على الموقع نماذج، مش شغل عملاء: مونتاج على فووتاج البراندات نفسها اللي نشرته، ومكتوب عليها «نموذج». مفيش شغل عميل حقيقي معروض على الصفحة، ومش بنقول غير كده.",
    revisions: "تعديلين على كل تسليم، والمراجعة عندك قبل النشر.",
    order:
      "ابعتلنا معلومات شغلك: منتجاتك، أسعارك، طريقة التوصيل، واللي بيميزك. بنرد عليك بعرض مكتوب فيه اللي داخل، وميعاد التسليم، وعدد التعديلات.\n" +
      "واتساب: " + WHATSAPP + "\nأو ابعت من فورم «اطلب عرض سعر»: " + QUOTE,
    limits:
      "اللي مش بنعمله: مفيش أرقام ولا نتايج ولا شهادات عملاء من عندنا، مفيش وعود بمبيعات، مفيش تصوير، مفيش إعلانات مدفوعة، ومفيش نشر أو ردود من حسابك.",
    contact: "كلّمنا على واتساب: " + WHATSAPP + "\nأو اطلب عرض سعر من هنا: " + QUOTE,
    outofscope:
      "الموقع بيبيع باقات محتوى عربي: منشورات مصممة، سكريبتات ريل، وخطة نشر بترتيب الرسائل. مفيش عندنا تصميم مواقع ولا برمجة ولا إعلانات مدفوعة.\nلو سؤالك عن حاجة تانية، كلّمنا على واتساب: " + WHATSAPP,
    unknown:
      "السؤال ده معنديش له إجابة مؤكدة، ومش هخترع رقم أو نتيجة. أقدر أجاوبك عن الأسعار، والتسليم، واللي داخل في الباقات، وطريقة الطلب — أو كلّمنا على واتساب: " + WHATSAPP,
  },
  en: {
    month:
      "The month is $75 for the first 3 clients: a 30-day plan with the order of the messages, 12 designed posts ready to publish, 4 reel scripts you shoot on your phone, and two revisions per delivery. Full delivery within 7 days.\n" +
      "You pay $25 at the start of the week and $50 after the week is published on your page.",
    trial:
      "The trial week is $25: 3 designed posts, 1 reel script you shoot on your phone, the week's schedule (what goes out when, and why), and the tone adjusted until it sounds like you.\n" +
      "In your hands within 3 days, and the $25 is fully credited against the month if you continue.",
    price:
      "The price is written on the page: a $25 trial week and a $75 month for the first 3 clients.\n" +
      "The $25 is fully credited against the month if you continue, and the remaining $50 is paid after your week has been published on your page.",
    delivery:
      "The trial week is in your hands within 3 days of receiving your information, and the month is fully delivered within 7 days.",
    services:
      "What you get: designed posts ready to publish, reel scripts you shoot on your phone, and a publishing plan with the order of the messages and their dates — all built from your own information: your products, your prices, the way you work.\n" +
      "We write and design; you publish from your own account.",
    samples:
      "The reels on the page are samples, not client work: edits on footage the brands published themselves, each marked as a sample. No real client engagement is shown, and we do not describe them as one.",
    revisions: "Two revisions per delivery, and you approve everything before it is published.",
    order:
      "Send us your information: your products, your prices, how you deliver, and what sets you apart. We reply with a written quote: what is included, the delivery date and the number of revisions.\n" +
      "WhatsApp: " + WHATSAPP + "\nOr use the quote form: " + QUOTE,
    limits:
      "What we do not do: no invented numbers, results or testimonials, no promises of sales, no shooting, no paid ads, and no publishing or replying from your account.",
    contact: "Message us on WhatsApp: " + WHATSAPP + "\nOr request a quote here: " + QUOTE,
    outofscope:
      "This page sells Arabic content packages: designed posts, reel scripts and a publishing plan. We do not build websites, apps or paid ads.\nFor anything else, message us on WhatsApp: " + WHATSAPP,
    unknown:
      "I do not have a confirmed answer to that, and I will not invent a number or a result. I can answer about pricing, delivery, what the packages include, and how to order — or message us on WhatsApp: " + WHATSAPP,
  },
};

const RULES = [
  ["month", ["الشهر", "شهر", "باقه", "باقات", "month", "package"]],
  ["trial", ["تجربه", "تجرب", "اجرب", "جرب", "اسبوع", "trial", "week"]],
  ["price", ["سعر", "اسعار", "بكام", "كام", "تكلفه", "جنيه", "دولار", "price", "cost", "25", "75"]],
  ["delivery", ["تسليم", "متى", "امتى", "امتي", "مده", "ايام", "يوم", "delivery", "when", "deadline"]],
  ["outofscope", ["موقع", "مواقع", "برمجه", "ابليكيشن", "تطبيق", "اعلانات", "seo", "ads", "website"]],
  ["services", ["خدمه", "خدمات", "بتعملوا", "منشورات", "منشور", "سكريبت", "محتوى", "services", "content"]],
  ["samples", ["اعمال", "نموذج", "نماذج", "ريلز", "شغل", "work", "samples", "portfolio"]],
  ["revisions", ["تعديل", "مراجعه", "revision", "review"]],
  ["limits", ["ضمان", "نتايج", "مبيعات", "وعد", "guarantee", "results"]],
  ["order", ["اطلب", "طلب", "ابدا", "اشترك", "order", "start", "quote", "عرض سعر"]],
  ["contact", ["تواصل", "واتساب", "رقم", "contact", "whatsapp"]],
];

function norm(s) {
  return (s || "")
    .toLowerCase()
    .replace(/[\u064B-\u0652\u0670]/g, "")
    .replace(/[أإآ]/g, "ا")
    .replace(/ى/g, "ي")
    .replace(/ة/g, "ه")
    .replace(/[^\w\u0600-\u06FF\s]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function answer(message, lang) {
  const set = ANSWERS[lang === "en" ? "en" : "ar"];
  const m = norm(message);
  if (!m) return set.unknown;
  let best = null;
  let bestScore = 0;
  for (const [key, words] of RULES) {
    let score = 0;
    for (const w of words) if (m.includes(norm(w))) score += 1;
    if (score > bestScore) {
      bestScore = score;
      best = key;
    }
  }
  return best ? set[best] : set.unknown;
}

export async function onRequest(context) {
  const { request } = context;
  const url = new URL(request.url);
  const lang = url.searchParams.get("lang") === "en" ? "en" : "ar";
  let message = "";
  try {
    if (request.method === "POST") {
      const body = await request.json();
      message = (body && body.message) || "";
    } else {
      message = url.searchParams.get("q") || "";
    }
  } catch (err) {
    message = "";
  }

  return new Response(JSON.stringify({ reply: answer(message, lang), lang }), {
    status: 200,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
  });
}
