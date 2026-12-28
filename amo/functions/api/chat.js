// Answers the site's assistant from the offer we actually sell.
// No model call and no invented facts: every number here comes from the
// packages on the home page. Anything we cannot answer is said plainly.

const WHATSAPP = "https://wa.me/201064723739";
const QUOTE = "https://abd-elaal.nzmly.com/l/amo-agent";

const ANSWERS = {
  month:
    "الشهر بـ75 دولار: خطة 30 يوم بترتيب الرسائل، 12 منشور مصمم جاهز للنشر، 4 سكريبتات ريل تصورها بموبايلك، وتعديلين على كل تسليم. التسليم كامل خلال 7 أيام.\n" +
    "بتدفع 25 دولار أول الأسبوع، و50 دولار بعد ما الأسبوع ينزل على صفحتك. السعر ده لأول 3 عملاء، وبعد كده الشهر 95–110 دولار.",
  trial:
    "أسبوع التجربة بـ25 دولار: 3 منشورات مصممة، سكريبت ريل واحد تصوره بموبايلك، وجدول نشر الأسبوع (إيه اللي ينزل إمتى وليه)، ونبرة الكلام تتظبط لحد ما تبقى صوتك.\n" +
    "الأسبوع في إيدك خلال 3 أيام، والـ25 دولار تتخصم بالكامل من الشهر لو كملت.",
  price:
    "السعر واضح ومكتوب: أسبوع تجربة بـ25 دولار، والشهر بـ75 دولار لأول 3 عملاء (بعد كده 95–110 دولار).\n" +
    "الـ25 دولار بتتخصم بالكامل من الشهر لو كملت، والباقي 50 دولار بتدفعه بعد ما الأسبوع ينزل على صفحتك.",
  delivery:
    "أسبوع التجربة في إيدك خلال 3 أيام من ما نستلم معلومات شغلك، والشهر تسليم كامل خلال 7 أيام.",
  services:
    "اللي بتاخده: منشورات مصممة جاهزة للنشر، سكريبتات ريل تصورها بموبايلك، وخطة نشر بترتيب الرسائل ومواعيدها — كلها مبنية من معلوماتك انت: منتجاتك وأسعارك وطريقة شغلك.\n" +
    "إحنا بنكتب ونصمم، وانت اللي بتنشر من حسابك.",
  samples:
    "الريلز اللي على الموقع نماذج، مش شغل عملاء: مونتاج على فووتاج البراندات نفسها اللي نشرته، ومكتوب عليها «نموذج». مفيش شغل عميل حقيقي معروض على الصفحة، ومش بنقول غير كده.",
  outofscope:
    "الموقع بيبيع باقات محتوى عربي: منشورات مصممة، سكريبتات ريل، وخطة نشر بترتيب الرسائل. مفيش عندنا تصميم مواقع ولا برمجة ولا إعلانات مدفوعة.\nلو سؤالك عن حاجة تانية، كلّمنا على واتساب: " + WHATSAPP,
  revisions:
    "تعديلين على كل تسليم، والمراجعة عندك قبل النشر.",
  order:
    "ابعتلنا معلومات شغلك: منتجاتك، أسعارك، طريقة التوصيل، واللي بيميزك. بنرد عليك بعرض مكتوب فيه اللي داخل، وميعاد التسليم، وعدد التعديلات.\n" +
    "واتساب: " + WHATSAPP + "\nأو ابعت من فورم «اطلب عرض سعر»: " + QUOTE,
  limits:
    "اللي مش بنعمله: مفيش أرقام ولا نتايج ولا شهادات عملاء من عندنا، مفيش وعود بمبيعات، مفيش تصوير، مفيش إعلانات مدفوعة، ومفيش نشر أو ردود من حسابك.",
  contact:
    "كلّمنا على واتساب: " + WHATSAPP + "\nأو اطلب عرض سعر من هنا: " + QUOTE,
  unknown:
    "السؤال ده معنديش له إجابة مؤكدة، ومش هخترع رقم أو نتيجة. أقدر أجاوبك عن الأسعار، والتسليم، واللي داخل في الباقات، وطريقة الطلب — أو كلّمنا على واتساب: " + WHATSAPP,
};

const RULES = [
  ["month", ["الشهر", "شهر", "باقه", "باقات", "month", "package"]],
  ["trial", ["تجربه", "تجرب", "اجرب", "جرب", "اسبوع", "trial", "week"]],
  ["price", ["سعر", "اسعار", "بكام", "كام", "تكلفه", "دولار", "price", "cost", "25", "75"]],
  ["delivery", ["تسليم", "متى", "امتى", "امتي", "مده", "ايام", "يوم", "delivery", "when", "deadline"]],
  ["outofscope", ["موقع", "مواقع", "برمجه", "ابليكيشن", "تطبيق", "اعلانات", "seo", "ads"]],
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

function answer(message) {
  const m = norm(message);
  if (!m) return ANSWERS.unknown;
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
  return best ? ANSWERS[best] : ANSWERS.unknown;
}

export async function onRequest(context) {
  const { request } = context;
  let message = "";
  try {
    if (request.method === "POST") {
      const body = await request.json();
      message = (body && body.message) || "";
    } else {
      message = new URL(request.url).searchParams.get("q") || "";
    }
  } catch (err) {
    message = "";
  }

  return new Response(JSON.stringify({ reply: answer(message) }), {
    status: 200,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
  });
}
