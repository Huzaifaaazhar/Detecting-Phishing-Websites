# Presentation Script: Phishing Website Detection Using Incomplete Signals

**Language:** English + Roman Urdu · **Target time:** 8–9 minutes, excluding Q&A  
**Muhammad Khalil Ashraf:** Slides 1–6 · **Huzaifa Azhar:** Slides 7–12 · **Both:** Slide 13

Follow the [13-slide PowerPoint](Phishing_Project_Submission_Presentation.pptx). Text in brackets is a cue, not something to read aloud.

## Muhammad Khalil Ashraf — Slides 1–6

### Slide 1 — Project Title

Assalam-o-Alaikum, Sir. Main Muhammad Khalil Ashraf hoon, aur mere saath Huzaifa Azhar hain. Hamara project hai **Phishing Website Detection Using Incomplete Signals**.

Humne ek simple question se start kiya: agar kisi website ka URL available ho, lekin page load na ho, to kya phishing detector phir bhi sahi decision le sakta hai? Aaj hum dikhayenge ke jab information missing ho, model ki performance kitni change hoti hai, aur training mein kya change usay behtar bana sakta hai.

### Slide 2 — Problem Statement

Phishing websites aksar kisi trusted service ki nakal karti hain, taake users apni login details share kar dein. A detector URL ke clues, jaise address ki length, aur page ke clues, jaise login forms, dono use kar sakta hai. Lekin agar page time out ho jaye, to page ke clues available nahi honge.

[Point to the two recall numbers.] Is example mein standard decision tree ne complete data par almost 100 percent phishing examples detect kiye. Jab humne 30 percent feature values randomly hide ki, to recall around 75 percent reh gaya. Yani complete data par acha score zaroori nahi ke missing data par bhi acha ho.

### Slide 3 — Project Objectives

Hamare teen objectives thay. Pehla, measure karna ke missing information se performance kitni girti hai. Doosra, dekhna ke model ko incomplete examples par train karne se detection improve hoti hai ya nahi. Teesra, check karna ke improvement ke saath legitimate sites bhi zyada flag to nahi ho rahi.

Humne do public UCI datasets use kiye: **Phishing Websites** aur **PhiUSIIL**. Inke features alag hain, is liye humne inko merge nahi kiya; experiments separately run kiye. Dono datasets mein source values missing nahi thi, is liye missingness humne khud simulate ki.

### Slide 4 — Proposed Methodology

Sab se pehle humne dono datasets ke labels consistent banaye: phishing equals one. Phir duplicate feature patterns ko ek hi group mein rakha, taake ek copy training aur doosri testing mein na chali jaye.

[Point to the 50/25/25 bar.] Standard model ne complete examples dekhe. Masked model ke liye half training rows complete rakhi, ek quarter mein kuch cells randomly hide kiye, aur doosre quarter mein saare page features hide kiye.

Testing mein bhi do scenarios thay: **random cells** hide karna, aur selected **rows ke poore page features** hide karna. Dono ko 10, 20, aur 30 percent par test kiya, har level par teen different mask draws ke saath. Dono model versions ko bilkul same test masks mile.

### Slide 5 — System Architecture / Workflow

[Trace the diagram from the top row to the two branches.] Yeh offline pipeline hai. Raw CSV aur ARFF files load hoti hain, data audit hota hai, aur phir grouped train-test split banta hai.

Training side par hum standard model ke settings select karte hain. Wohi settings masked version ke liye reuse hoti hain, lekin uski training mixed data par hoti hai. Test side par hum clean aur masked copies banate hain. Important point yeh hai ke model selection ke liye test data use nahi hota. End par dono models ki predictions se hum metrics aur charts generate karte hain.

### Slide 6 — Tools & Technologies

Humne Python use ki, pandas data loading aur summaries ke liye, aur NumPy masking aur calculations ke liye. Scikit-learn ne model pipelines aur grouped cross-validation handle ki. Matplotlib se result charts banaye, aur GitHub par code aur results version-control kiye.

Humare **nine automated tests** pass hue. In mein checks thay ke train aur test ke groups overlap na karein, aur masks expected values hi hide karein.

**Handoff:** Ab Huzaifa explain karenge ke models implement kaise huay aur in tests ke results kya nikle.

## Huzaifa Azhar — Slides 7–12

### Slide 7 — Implementation

Thank you, Khalil. Humne teen classifiers compare kiye: **logistic regression** as a linear baseline, **decision tree** as a rule-based model, aur **random forest**, jo 32 trees ka ensemble hai.

Jab values missing hoti hain, model pipeline numeric values ko median se aur categorical values ko most frequent category se fill karti hai. Categorical values one-hot encode hoti hain, aur numeric scaling sirf logistic regression ke liye hai. Yeh preprocessing training ke andar fit hoti hai, taake test data ki information model tak pehle se na pohanchay.

### Slide 8 — Results & Findings

[Point to the decision-tree bars on the right.] Coral standard training hai, aur green masked training. Sab se clear improvement PhiUSIIL ke decision tree mein tha. Jab 30 percent individual feature values hide ki gayin, recall **75.46 percent se 98.02 percent** ho gaya. Recall ka matlab hai: actual phishing examples mein se kitne model ne catch kiye.

Yeh **22.56 percentage points** ka gain hai. Aur agar hum dono datasets, teen models, aur saare missing-data scenarios aur rates dekhein, recall **36 mein se 34** comparisons mein improve hua. F1, jo precision aur recall ko combine karta hai, **36 mein se 30** comparisons mein improve hua.

### Slide 9 — Performance Evaluation

[Point to the middle chart, then move to the right.] Ab doosra scenario dekhein. Jab 30 percent test rows ke saare page features hide kiye, PhiUSIIL random forest ka recall **91.31 se 99.51 percent** ho gaya.

Lekin improvement ka cost bhi tha. Phishing Websites dataset par, jab 30 percent random cells hidden thay, standard random forest ka false-positive rate **2.71 percent** tha, aur masked version ka **4.82 percent**. Yani har 1,000 legitimate examples par, takreeban **27 ki jagah 48** ghalat flags. Is model ka clean-data F1 bhi thora gira. Isi liye sirf accuracy dekh kar hum decide nahi kar sakte ke kaunsa model better hai.

### Slide 10 — Challenges & Limitations

Ek main challenge yeh tha ke datasets mein duplicate feature patterns thay, aur kuch patterns ke labels bhi conflicting thay. Grouped split se humne related rows ko train aur test mein separate hone se roka.

Lekin study ki limitations hain. Har dataset ka ek held-out split tha, aur missingness simulated thi. Real website failures different ho sakte hain. Humne live websites par system deploy ya validate nahi kiya. Is liye results controlled benchmarks ke liye evidence hain, production performance ki guarantee nahi.

### Slide 11 — Conclusion

Hamara main takeaway yeh hai: **agar deployment mein features miss ho sakte hain, to evaluation mein bhi missing data test karna chahiye.**

Masked training se 36 mein se 34 comparisons mein recall improve hua, lekin sirf **3 comparisons** mein recall behtar hua aur false-positive rate nahi barha. Yani masked training useful hai, lekin har situation mein best choice nahi. Decision depend karta hai ke aap ke liye phishing miss karna zyada costly hai ya legitimate site ko flag karna.

### Slide 12 — Future Work

Next step yeh hoga ke decision threshold tune karein aur dekhein ke kya recall ka gain rakhte hue false alarms kam kiye ja sakte hain. Hum multiple splits aur time-based testing bhi try karna chahenge, taake pata chale ke results different samples aur newer data par kitne stable rehte hain.

Finally, real page-fetch failures se missingness patterns lena aur gradient boosting se comparison karna useful hoga. Yeh proposed work hai; current results mein yeh experiments include nahi hain.

## Both — Slide 13: Thank You

**Huzaifa:** To summarize, training on incomplete examples helped catch more phishing in our tests, but the extra false alarms also matter.

**Khalil:** Thank you, Sir, for your time. Agar aap ka koi sawal ho, we'd be happy to answer.

## Quick Q&A Practice

| Likely question | Suggested answer |
| --- | --- |
| **Sirf accuracy kyun nahi report ki?** | **Huzaifa:** Accuracy overall score deti hai. Recall batata hai kitni phishing catch hui, aur false-positive rate batata hai kitni legitimate sites ghalat flag hui. Dono mistakes ka cost alag hai. |
| **Random aur page-block masking mein farq kya hai?** | **Khalil:** Random masking mein scattered feature cells hide karte hain. Page block mein selected rows ke saare page-related features hide karte hain. Is liye 30 percent cells aur 30 percent rows ek hi cheez nahi hain. |
| **Grouped split kyun use kiya?** | **Khalil:** Agar identical feature rows train aur test dono mein aa jayen, score artificially high ho sakta hai. Grouping se identical patterns, aur PhiUSIIL mein exact domains, ek hi side par rehte hain. |
| **Kya masked training hamesha better thi?** | **Huzaifa:** Nahi. Recall 34 out of 36 comparisons mein improve hua, lekin sirf 3 mein recall improve hua without increasing the false-positive rate. |
| **Kya yeh live phishing detector hai?** | **Either:** Nahi, yeh offline benchmark study hai. Live deployment se pehle real fetch failures aur recent data par validation chahiye. |
| **Aap dono ki contribution kya thi?** | **Khalil:** Maine dataset loading, audit, feature policy, tests aur documentation par kaam kiya. **Huzaifa:** Maine splitting, masking, models, experiment runner, metrics aur reporting par kaam kiya. |
