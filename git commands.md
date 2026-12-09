git branch
Harfni saytdan oling. B o'rniga o'z harfingizni yozing:
echo "B" > src/variant.txt
python3 src/partner/check_lavka.py
python3 src/report.py
git add src/variant.txt src/notes.md src/report.py src/incident.md
git status
git commit -m "D10: incident investigation, report.py, notes and safeguards"
git push -u origin develop
git log --oneline -3
git status
git add src/notes.md
git commit -m "D10: notes for tasks 1-2"
git push
tekshirish kodlari:
python3 src/partner/check_lavka.py bu 3 topshiriq
python3 src/report.py bu 4
Javoblarni rasmiy tekshiruvchi bilan solishtiring (eng muhim buyruq)
REPORT_LANG=ru python3 src/partner/verify.py
