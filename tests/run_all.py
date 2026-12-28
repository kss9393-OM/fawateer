#!/usr/bin/env python3
"""مشغّل اختبارات فواتيري: يشغّل كل سيناريو في متصفح حقيقي (Playwright) مقابل سحابة وهمية،
ويفشل إن ظهر خطأ JavaScript أو استثناء، أو غابت نتيجة متوقعة. يُشغَّل في CI قبل كل نشر.

الاستخدام: python3 tests/run_all.py [اسم_اختبار ...]
يتطلب: pip install playwright && python -m playwright install chromium، وبناء web/dist أولاً.
"""
import os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')

# نتائج يجب أن تظهر في مخرجات كل اختبار (تحمي من التراجع الصامت في المنطق)
CHECKS = {
    't_merge.py': ["A ['P1,P2', 'R1,R2'] B ['P1,P2', 'R1,R2']", "after delete A ['P2', 'R1,R2'] B ['P2', 'R1,R2']",
                   "reverse A ['P2,P3,P4', 'R1,R2'] B ['P2,P3,P4', 'R1,R2']"],
    't_rent.py': ["calc0 {'due': 1200, 'ar': 1200, 'st': 'late'", "calc2 {'ar': 0, 'adv': 100, 'st': 'ok'", 'cloud rentals 2'],
    't_bills.py': ['estimate now 31.45', 'inv count 7', 'unpaid 3'],
    't_v17a.py': ['rent after clear 300', 'rent after bounce 0', 'kcalc [30, 12000, 11400, 11400]', 'warn shown True', 'over 5000', 'k paid after out cheque 17400'],
    't_v17b.py': ['أعلى 67% من المعتاد', 'دفع مكرر محتمل', 'loan in fc 850'],
    't_v17c.py': ["دفعت خمسة وأربعين ريال كهرباء البيت نقداً => [45, 'bill'", "فاتورة الماء ١٢ ريال و ٥٠٠ بيسة => [12.5", "دفعت ثلاثمية وخمسين ريال للإنترنت => [350",
                  "قبضت من أحمد الحارثي ثلاث مية ريال إيجار شقة 3 => [300, 'rent'", "دفعت ريال ونص قهوة => [1.5", "غداء العمال ستطعش ريال بالبطاقة => [16",
                  "bill paid ['paid:45:cash']", 'rent 300 إيصال استلام', 'tap-> #/bills'],
    't_bio.py': ["lock shown ['welcomescr open', '","الخير، خالد']", 'unlocked False', 'on True'],
    't_desk.py': ['F1 opens nothing: True | kbd button gone: True | alt labels gone: True','no shortcut: \narchive -> #/archive'],
    't_idb.py': ["True, ['inv_old']]"],
    't_fin.py': ['form acc default True','acc follows method True','rent acc default True','balances [1425, 270]','after auto 0 True',"recon [4, 3, ['BANK CHARGES:-1.5'], 0, 1411.5, 1413]",'after add bal 1411.5',':525:true',"vat [25,"],
    't_nav.py': ['groups المصروفات|الدخل|أموالي|التقارير|النظام','side-> #/accounts','totalAmount>450.5>999','log after merge 2','#/rents -> inc OK','#/accounts -> money OK','#/analytics -> more OK'],
    't_props.py': ["default ['بناية كرشا', 'محل 1 (شاغرة)', '250']","linked ['بناية كرشا', 'محل 1', True, True, 250]","second default ['محل 2 (شاغرة)'",'double warn محل 1 في بناية كرشا مؤجرة حالياً',"prefill ['شقة 2 (شاغرة)', '180']",'renamed بناية كرشا الجديدة/شقة 2 | بناية كرشا الجديدة/محل الزاوية','vacline  شاغرة: محل 2، شقة 1، شقة 3'],
    't_assets.py': ["prefill ['بناية كرشا', 'maintenance', 'صيانة', True]","saved ['بناية كرشا', 'u1', 'maintenance']",'unit select appears True','صيانة دورية: صيانة المكيفات | متأخرة 3 يوم','fc has plan True',"plan prefill ['120', 'صيانة المكيفات']",'plan advanced [True, True]',"asset totals ['maintenance:165', 'development:900']","occ [4, 2, 'محل 2:45:375,شقة 2:200:1200']",'occ stats 50% | 2 | 430.000'],
    't_study.py': ['nav item True','uni levels بكالوريوس,ماجستير,دكتوراه','rows 400+400+400','calc [1200, 0, 400, 1, \'late\']','pay default 400',"after pay [500, 700, 0, 'active', '0/300/400']",'balance 4500','wife filter 2 800.000',"renew ['الصف السادس', '2027/2028', 3, 0]",'hidden [False, True, False]','hub tile hidden True','shown again True'],
    't_family.py': ['default role family','wife perms family',"'projects': 0, 'debts': 0, 'acc': 0, 'tu': 'سارة', 'pc': 'مصروف البيت'",'wife nav home,archive,bills,study,household,devices,settings','debts route True',"wife home True tabs ['none', 'block']",'wife expense True خضار وفواكه True','wife delete admin True','wife self tuition opts child,wife','admin sees [True, 600, 52.5] log True','server perms viewer',"viewer data ['viewer', True, True] viewer write True","back to family ['family', 0, 0, True]",'family can pay bill True','paid locally True','after reduce [1, False] server unpaid True','buttons hidden {"#/bills":0,"#/studyone/tu_k":0,"#/household":0,"#/":0,"#/archive":0,"fab":true,"mic":true}','direct attempt لا تملك صلاحية هذا الإجراء. صلاحيتك في هذا القسم «مشاهدة»','invform route True',"hh tpl levels ['1', '1', '1', '2']",'server tpl household 1 2','hh page [True, 0, False]','added hh True','edited own 19.5','no edit on admin True','direct edit admin لا تملك صلاحية','general invoice لا تملك صلاحية','invform True','bill pay 0','deleted own True','admin got [True, True, 40]'],
    't_propinfo.py': ['info closed for new True',"saved {'usage': 'resCom', 'surveyNo': '2-11-14-03-0045', 'plotNo': '312', 'blockNo': '14', 'landArea': 600, 'builtArea': 1450, 'deedNo': '2019/55812', 'mapUrl': 'https://maps.app.goo.gl/abc123XYZ', 'units': 2}",'مساحة الأرض 600 م² | مساحة البناء 1,450 م²','قيمة المتر التقديرية 300.000','badge سكني تجاري map https://maps.app.goo.gl/abc123XYZ','copied 2-11-14-03-0045','info open on edit True 312',"bad url '' fallback True",'list badge سكني تجاري','empty prompt True'],
    't_theme.py': ['accents كلاسيكي,وردي,أزرق,بنفسجي,كحلي,رمادي default classic',"pink ['pink', '#c2185b', 'pink', 'rgb(194, 24, 91)']",'pink dark #f06292',"classic ['classic', '#0f766e']",'persist navy'],
    't_permsync.py': ['family projects 0',"after reopen ['viewer', 2, 4, 6]",'self-heal 2','write buttons {}','fab True'],
    't_custody.py': ["saved perms {'pettyCash': 2} {'pettyCash': ['pc_bro']","bro data {'pc': 'عُهدة سالم - البناء', 'inv': 0, 'projects': 0, 'debts': 0, 'vendors': 0, 'rentals': 0, 'acc': 0}",'bro nav لوحة العُهدة,المزامنة والأجهزة,التحديثات,الإعدادات','bro tabs home:1,exp:0,inc:0,money:0,more:1','bro routes archive:x,hub/exp:x,study:x,bills:x,updates:ok,more:ok','bro more المزامنة والأجهزة,التحديثات,الإعدادات','custody cats مواد بناء,وقود السيارة,صيانة','self approve pending','general inv denied','other custody denied',"server [('مؤسسة الإسمنت', 'pending'), ('محطة شل', 'pending')]",'admin alert 2 فاتورة عُهدة بانتظار اعتمادك','approvals list 2','default project True True',"admin state ['approved', '[[true,true,120]]', 'rejected', 'الصورة غير واضحة']","bro sees ['approved', 'rejected', True, True, True]",'edit approved denied','resubmitted pending',"admin after ['pending', 1, True]","task defaults [True, True, 'مواد بناء']","task saved ['إسمنت', 50, 'كيس', 'بناء المنزل', True]",'bro notified True','bro home task [True, True]',"do modal ['تنفيذ مهمة: إسمنت', '50', 'مواد بناء']",'task invoice pending 48 1.979 نُفّذت، بانتظار الاعتماد','ap from task [True, True, True, True]','bro task approved approved'],
    't_en.py': ["lang ['en', 'ltr', True]",'arabic left 0','chart ltr True','back arrow flipped True',"back to arabic ['ar', 'rtl', False, 'الإعدادات والأمان']"],
    't_diag.py': ['ok:السحابة', 'ok:البصمة أو الوجه', 'ok:ملفات التطبيق', "reported [('act:boom · عطل تجريبي', 'mobile'"],
}
ORDER = ['t_merge.py', 't_v17a.py', 't_v17b.py', 't_v17c.py', 't_bills.py', 't_rent.py', 't_bio.py', 't_v15.py', 't_cloud.py', 't_desk.py', 't_shots.py', 't_idb.py', 't_diag.py', 't_fin.py', 't_nav.py', 't_props.py', 't_assets.py', 't_study.py', 't_family.py', 't_propinfo.py', 't_theme.py', 't_permsync.py', 't_custody.py', 't_en.py']


def run(name):
    t0 = time.time()
    p = subprocess.run([sys.executable, os.path.join(HERE, name)], cwd=OUT, capture_output=True, text=True, timeout=420)
    out = p.stdout + p.stderr
    problems = []
    if p.returncode != 0 or 'Traceback' in out:
        problems.append('استثناء أو خروج بخطأ')
    for m in re.finditer(r'ERR[^\[\n]*\[(.*)\]', out):
        if m.group(1).strip():
            problems.append('أخطاء JavaScript: ' + m.group(1)[:300])
    for c in CHECKS.get(name, []):
        if c not in out:
            problems.append('نتيجة متوقعة غائبة: ' + c)
    return problems, out, time.time() - t0


def main():
    os.makedirs(OUT, exist_ok=True)
    names = sys.argv[1:] or ORDER
    failed = 0
    for n in names:
        problems, out, dt = run(n)
        flaky = False
        if problems:  # اختبارات الواجهة قد تتأثر بتوقيت الجهاز: إعادة واحدة، ويُذكر ذلك صراحة
            first = problems
            problems, out, dt = run(n)
            flaky = not problems
            if flaky:
                print(f'! {n}: نجح في المحاولة الثانية (غير مستقر): ' + '; '.join(first)[:200])
        print(f"{'✗' if problems else '✓'} {n} ({dt:.0f}s){' (غير مستقر)' if flaky else ''}", flush=True)
        if problems:
            failed += 1
            for x in problems:
                print('   - ' + x)
            print('   ---- آخر المخرجات ----')
            print('\n'.join('   ' + l for l in out.strip().splitlines()[-25:]))
    print(f'\n{len(names) - failed}/{len(names)} ناجحة')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
