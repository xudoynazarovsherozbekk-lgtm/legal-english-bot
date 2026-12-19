// Interaktiv topshiriqlar. type: match | fill | tf | order
window.TASKS = [
{ title: "Namuna: So'z va ta'rif", type: "match", instruction: "Har bir so'zni ta'rifi bilan moslang.",
  items: [["plaintiff","The person who brings a case to court"],["defendant","The person accused or sued"],["verdict","The decision of a jury"],["embezzlement","Stealing money you were trusted to look after"]] },
{ title: "Namuna: Bo'sh joyni to'ldiring", type: "fill", instruction: "Gapga mos so'zni tanlang.",
  items: [
    { s: "The ___ decided that the defendant was guilty.", a: "jury", options: ["jury","witness","clerk"] },
    { s: "The accountant was charged with ___ after stealing company funds.", a: "embezzlement", options: ["robbery","embezzlement","forgery"] },
    { s: "Parliament voted to ___ the old law.", a: "repeal", options: ["repeal","enact","sue"] } ] },
{ title: "Namuna: True / False", type: "tf", instruction: "Gap to'g'ri (True) yoki noto'g'ri (False)ligini belgilang.",
  items: [
    { s: "A plaintiff is the person who starts a lawsuit.", a: true },
    { s: "Robbery means making a false copy of a document.", a: false },
    { s: "A verdict is given at the end of a trial.", a: true } ] },
{ title: "Namuna: Gap tuzing", type: "order", instruction: "So'zlarni to'g'ri tartibda bosib, gap tuzing.",
  items: [
    { words: ["The","judge","sentenced","him","to","prison"] },
    { words: ["She","signed","the","contract","yesterday"] } ] }
];
