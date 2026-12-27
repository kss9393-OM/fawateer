# خادم فواتيري السحابي (Supabase)

- المشروع: `fawateer` (`tcwurdqdgqjohelgpvtp`) في منطقة ap-south-1.
- الجداول في المخطط الخاص `fw`، وهو غير مكشوف عبر الواجهة البرمجية. الصلاحيات مسحوبة من `anon` و`authenticated`، وRLS مفعّل دون سياسات.
- التطبيق يتعامل فقط مع دوال `public.fw_*`، وكلها `SECURITY DEFINER` وتتحقق من رمز الجلسة عبر `fw.me()`.

| الدالة | الغرض |
|---|---|
| `fw_signup` / `fw_login` / `fw_logout` / `fw_me` | الحسابات والجلسات: bcrypt، وقفل مؤقت بعد 5 محاولات، وجلسة 180 يوماً تتجدد تلقائياً |
| `fw_members` / `fw_add_member` / `fw_set_password` / `fw_remove_member` | مستخدمو الحساب، وصلاحيات المدير |
| `fw_push` / `fw_pull` | مزامنة السجلات: آخر تعديل يفوز، وتسلسل خادم للسحب التدريجي، وحذف ناعم. المجموعات المسموحة: projects, budgetItems, vendors, invoices, receivables, pettyCash, recurring (أُضيفت في 1.5) |
| `fw_img_names` / `fw_img_put` / `fw_img_get` | صور الفواتير والمستندات (حتى 4 ميغابايت للصورة) |
| `fw_qr_request` / `fw_qr_approve` / `fw_qr_grant` / `fw_qr_claim` | الدخول بالباركود في الاتجاهين، صالح لمرة واحدة ولمدة 3 إلى 5 دقائق |


## منع التوقف التلقائي (الخطة المجانية)
- الدالة `fw_ping()` تحدّث سطراً واحداً في `fw.heartbeat` ولا تُرجع بيانات.
- سير العمل `.github/workflows/keepalive.yml` يستدعيها مرتين يومياً (07:17 و 19:47 بتوقيت مسقط)، ويُشغَّل يدوياً من تبويب Actions عند الحاجة.
- إن فشل الاتصال ثلاث مرات يفشل التشغيل فيصل بريد تنبيه من GitHub. حينها افتح لوحة Supabase واضغط Restore.

## صلاحيات الأعضاء (2.2)
- عمود `fw.users.perms` (jsonb). القيمة null تعني صلاحية كاملة. الشكل: `{tpl, c:{coll:0..3}, scope:{tuitionWho, pettyCash, accounts, projects, inv}}`.
- `fw.can_read(perms, coll, data, uid)` تقرر ما يُرسل في `fw_pull` وما يُقبل في `fw_push`، وتُطبَّق على الصور عبر `fw.img_ok`. الحقل `_owner` يُختم من السحابة على كل سجل جديد يضيفه عضو محدود.
- `fw_set_perms(token, user, perms)` للمدير فقط. `fw_add_member` يقبل `p_perms`.
- (2.4) مصروف من عُهدة (`pettyCashId`) تحكمه صلاحية `pettyCash` لا `invoices`: المستوى 2 يضيف ويعدّل ويحذف ما يملكه، والمستوى 3 يعدّل الكل. لا يُقبل معه `recurringId` ولا توزيع على مشاريع، ولا نقله خارج العُهد المسموحة.
