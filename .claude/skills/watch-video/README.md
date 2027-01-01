# 🎬 خلّي Claude يتفرج على YouTube بدالك… ويتعلم منه Skill تفضل معاه على طول

<p align="center">
  <a href="#prompt"><img src="https://img.shields.io/badge/%E2%9A%A1%20GET%20THE%20PROMPT-COPY%20%26%20PASTE-F97316?style=for-the-badge" alt="خد الـ Prompt على طول" height="44"></a>
  <a href="#fill"><img src="https://img.shields.io/badge/%F0%9F%93%9D%20FILL%20YOUR%20DETAILS-NAME%20%C2%B7%20NICHE%20%C2%B7%20LINK-2563EB?style=for-the-badge" alt="املا بياناتك" height="44"></a>
</p>

<p align="center"><b>👆 دوس على الزرار البرتقاني وهتروح للـ Prompt على طول — املا الخانات والصقه في Claude Code.</b></p>

بتتفرج على كورس ٣ ساعات، وتاني يوم الصبح تكون ناسي نصه.
الـ Skill دي بتخلّي **Claude يتفرج على أي فيديو زي البني آدم**: يشوف المشاهد ويسمع الكلام، وبعدين يحوّل اللي اتعلمه لـ **Skill** يستخدمها معاك على طول.

هنا هتلاقي **الـ Skill نفسها ببلاش**، والـ **Prompts اللي بستخدمها بالظبط**، وكل واحد معاه شرح بيعمل إيه وامتى تستخدمه.

> 💡 انسخ الـ Prompt زي ما هو، وغيّر بس الحاجات اللي بين `[ ]`.

---

## 🧠 بتعمل إيه بالظبط؟

1. **بتسمع:** بتاخد الترجمة (subtitles) من YouTube لو موجودة، ولو مش موجودة بتفرّغ الكلام بـ Whisper على جهازك.
2. **بتشوف:** بتاخد صور من الفيديو كله وتحطها في صور مجمّعة (contact sheets) Claude يقراها.
3. **بتتعلم:** بتطلّع الفكرة الأساسية، والخطوات بالترتيب، والقواعد، والأمثلة، والغلطات اللي تتجنبها، وكل حاجة بالدقيقة.
4. **بتحفظ:** بتعمل Skill جديدة في فولدر `~/.claude/skills/` تفضل معاك في أي شغل جاي.

شغالة مع **YouTube** و **Podcasts** اللي على YouTube، وكمان ريلز **Instagram** و **TikTok** و **X**، وأي فيديو على جهازك. وبتفهم العربي، حتى المصري والخليجي.

---

## 🔌 الأول: نزّل الـ Skill (٣٠ ثانية)

**محتاج:** برنامج **Claude Code** (أو Claude Desktop مع Cowork). الموقع العادي claude.ai في المتصفح مش هينفع، لأنه مش بيشغّل برامج على جهازك.

1. افتح Claude Code والصق الجملة دي:
   ```
   Install this skill for me: https://github.com/Vidaaieg/watch-video
   Put the whole folder in ~/.claude/skills/watch-video
   Then check that python, yt-dlp and ffmpeg are installed. If anything is missing, tell me the exact command for my system and ask before installing.
   ```
2. لو Claude قالك حاجة ناقصة، نزّلها بالأمر اللي هيديهولك. للتوضيح، ده بيكون غالبًا:
   - على الماك: `brew install yt-dlp ffmpeg`
   - على الويندوز: `winget install yt-dlp.yt-dlp Gyan.FFmpeg`
   - مكتبة faster-whisper اختيارية، ومحتاجها بس للفيديوهات اللي من غير ترجمة (زي أغلب ريلز Instagram): `pip install faster-whisper`
3. افتح Claude Code من جديد عشان يشوف الـ Skill.

كل الأدوات دي **مجانية**، ومن غير أي API مدفوع.
📖 لو محتاج مساعدة في الـ Skills على Claude: https://support.claude.com

---

<a id="fill"></a>

## 📝 املا بياناتك الأول (مرة واحدة بس)

كل الـ Prompts اللي تحت بتستخدم نفس الخانات دي، فاملاها مرة واحدة وانسخها في أي Prompt.

| الخانة | تكتب فيها إيه | مثال |
|---|---|---|
| `[YOUR NAME]` | اسمك | Steven |
| `[CONTENT TYPE]` | مجالك أو نوع البيزنس | براند زيوت طبيعية / وكالة Media Buying |
| `[AUDIENCE]` | مين عميلك | ستات مهتمين بالصحة في مصر |
| `[LANGUAGE]` | اللغة اللي عايز بيها الـ Skill والنتايج | Egyptian Arabic |
| `[VIDEO LINK]` | لينك الفيديو (YouTube / ريل / بودكاست) | https://www.youtube.com/watch?v=... |
| `[VIDEO LINKS]` | كذا لينك، كل لينك في سطر | لينك ١ / لينك ٢ / لينك ٣ |
| `[SKILL NAME]` | اسم قصير للـ Skill بالإنجليزي ومن غير مسافات | sales-method |
| `[TOPIC]` | الفيديوهات دي عن إيه | Media Buying / E-commerce / البيع |
| `[TASK]` | الشغلانة اللي عايز الـ Skill تعملها | اكتبلي رد على عميل بيقول «غالي» |

<a id="prompt"></a>

### ⚡ Prompt واحد شامل — املا والصق

املا الخانات والصق ده في Claude Code بعد ما تنزّل الـ Skill:

```
Use the watch-video skill.

Here are my details:
- Name: [YOUR NAME]
- Business / niche: [CONTENT TYPE]
- My audience: [AUDIENCE]
- Language for the skill and outputs: [LANGUAGE]

Watch this video like a human: [VIDEO LINK]
1. Pull the frames and the full timestamped transcript, read ALL of the transcript and look at EVERY contact sheet.
2. Learn what it teaches: the core idea, the method step by step, the rules and why, the examples, templates or scripts it gives, and the mistakes to avoid. Put a timestamp next to each point.
3. Turn that knowledge into a reusable skill called [SKILL NAME] in ~/.claude/skills/[SKILL NAME]/SKILL.md, written as instructions for doing the job (not a summary of the video), adapted to my business and audience above. Add a Sources section with the link and the timestamps you used. If a skill with that name already exists, ask me before changing it.
4. Show me the skill, where you saved it, and one example prompt I can use tomorrow to trigger it.
```

**بيعمل إيه؟** بيتفرج على الفيديو كله، يطلّع الطريقة خطوة بخطوة بالدقيقة، ويحفظها كـ Skill متفصّلة على البيزنس بتاعك، وبعدين يوريك تستخدمها إزاي.

---

## 💬 الـ Prompts خطوة بخطوة

## 🎬 1. اتفرج واتعلم وحوّله لـ Skill (اللي في الريل)

لما يكون عندك فيديو واحد وعايز طريقته تفضل معاك.

```
Use the watch-video skill on this video: [VIDEO LINK]
Watch it, learn what it teaches step by step, and turn it into a skill I can use forever, called [SKILL NAME].
Write the skill in [LANGUAGE] and adapt the examples to my business: [CONTENT TYPE].
```

**بيعمل إيه؟** ده نفس الـ Prompt اللي في الريل، بس متظبط عشان الـ Skill تطلع باسم واضح ولغتك وأمثلة من شغلك.

---

## 📚 2. كذا فيديو في Skill واحدة

لما تكون عايز تجمع أحسن ٣ أو ٥ كورسات في موضوع واحد.

```
Use the watch-video skill on all of these videos about [TOPIC]:
[VIDEO LINKS]
Watch each one fully (frames + transcript), then merge what they teach into ONE skill called [SKILL NAME].
Where the teachers disagree, keep both views and say who said what, with timestamps.
Write it in [LANGUAGE] for my business: [CONTENT TYPE].
```

**بيعمل إيه؟** بيعمل Skill واحدة من كذا مدرب، ويوريك فين بيتفقوا وفين بيختلفوا.
**نصيحة:** ابدأ بـ ٣ فيديوهات بس. الجودة أهم من العدد.

---

## 📝 3. كورس طويل ← NOTES منظّمة

لما يكون عندك كورس ٣ ساعات ومش هتلحق تتفرج عليه.

```
Use the watch-video skill on this course: [VIDEO LINK]
Give me structured notes in [LANGUAGE]:
- the core idea in 2 lines
- the method as numbered steps
- the key numbers, tools and examples mentioned
- the mistakes to avoid
Put the timestamp next to every point so I can jump to it.
```

**بيعمل إيه؟** بيحوّل ساعات الفيديو لصفحة NOTES ترجعلها في دقايق.

---

## 💼 4. NOTES على مقاس البيزنس بتاعك

لما الفيديو عام (زي فيديوهات Alex Hormozi) وعايزه يتطبّق عليك إنت.

```
Use the watch-video skill on this video: [VIDEO LINK]
Don't summarise it. Apply it to MY business:
- Business: [CONTENT TYPE]
- Audience: [AUDIENCE]
Give me 5 concrete actions I can do this week based on the video, in [LANGUAGE], each with the timestamp of the idea it comes from.
```

**بيعمل إيه؟** بيحوّل الكلام العام لخطوات عملية تناسب طريقتك وأسلوبك والبيزنس بتاعك.

---

## 🎙️ 5. بودكاست ← أهم الأفكار

```
Use the watch-video skill on this podcast: [VIDEO LINK]
List the 10 most useful ideas in [LANGUAGE], each with the minute it was said, and mark the 3 that matter most for [CONTENT TYPE].
```

**بيعمل إيه؟** بيسمع البودكاست بدالك، ويطلّعلك الزتونة بالدقيقة.

---

## 📱 6. ريل Instagram أو TikTok ← ليه نجح

```
Use the watch-video skill on this reel: [VIDEO LINK]
Tell me: the exact hook, what is shown in the first 3 seconds, the structure with timestamps, the call to action, and why it worked. Then write me a version of the same idea for [CONTENT TYPE] in [LANGUAGE].
```

**بيعمل إيه؟** بيحلّل الريل زي ما صنّاع المحتوى بيحلّلوه، ويكتبلك نسخة لمجالك.

---

## 🛠️ 7. استخدم الـ Skill بعد ما اتعملت

```
Use my [SKILL NAME] skill to do this: [TASK]
Follow the skill's steps in order and tell me which step each part of your answer comes from.
```

**بيعمل إيه؟** بيخلّي Claude يشتغل بالطريقة اللي اتعلمها من الفيديو بالظبط، مش من دماغه.

---

## 🔎 8. سؤال عن لحظة معيّنة في الفيديو

```
Use the watch-video skill on this video: [VIDEO LINK]
What exactly does he say and show between [12:00] and [15:00]? Zoom into the frames if there is text, code or a slide on screen.
```

**بيعمل إيه؟** بيروح للحتة اللي محتاجها بس، ويقرا الكلام اللي على الشاشة كمان.

---

## 🇪🇬 تقدر تكتبله بالمصري كمان

```
استخدم الـ skill بتاعة watch-video.
اتفرج على الفيديو ده: [لينك الفيديو]
اتعلم الطريقة اللي بيشرحها خطوة بخطوة، وحوّلها لـ skill اسمها [اسم الـ skill] أقدر أستخدمها على طول، وخلّي الأمثلة على البيزنس بتاعي: [مجالك].
```

---

## ⚠️ نصايح مهمة

- **احترم صاحب الفيديو:** الـ Skill بتحفظ الطريقة بكلام Claude، ومعاها لينك الفيديو كمصدر. ماتنسخش الكورسات المدفوعة وتوزّعها.
- **راجع النتيجة:** الترجمة الأوتوماتيك ممكن تغلط في الأسامي والأرقام. لو في رقم مهم، ارجع للدقيقة اللي Claude كاتبها.
- **الكلام المصري بيطلع فصحى؟** قول لـ Claude يشغّل Whisper بموديل أكبر: `--whisper large-v3-turbo`
- **في كود أو كلام صغير على الشاشة؟** قوله يستخدم `--height 720` عشان يقرا أوضح.
- **الفيديوهات الخاصة (private):** مش هتشتغل غير لو Claude استخدم حسابك في المتصفح، وهو هيستأذنك الأول.

## 🚀 الخلاصة

| قبل | بعد |
|---|---|
| كورس ٣ ساعات وتنسى نصه تاني يوم | Skill بتطبّق الطريقة كل مرة |
| تتفرج على فيديو فيديو | Claude يتفرج على عشرات الفيديوهات |
| NOTES عامة مش بتنفعك | NOTES على مقاس البيزنس بتاعك |
| تدوّر على الدقيقة اللي فيها المعلومة | كل نقطة جنبها الدقيقة بتاعتها |

---

## 📂 جوه الـ Repo

| الملف | فيه إيه |
|---|---|
| `SKILL.md` | تعليمات الـ Skill اللي Claude بيقراها |
| `scripts/watch.py` | السكريبت اللي بيسحب الصور والكلام من الفيديو |
| `templates/learned-skill.md` | الشكل اللي الـ Skill الجديدة بتتكتب بيه |
| `PROMPTS.md` | Prompts جاهزة بالمصري |
| `examples/sales-3-minute-pitch/` | مثال حقيقي: Skill اتعملت من فيديو بيع |

---
لو استفدت، تابعني عشان فيه Skills وأتمتة أكتر جاية 🔥

**Steven Ayman — Vida AI** · Instagram: @steventawfik
