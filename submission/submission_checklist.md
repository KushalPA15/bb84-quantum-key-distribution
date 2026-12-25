# Submission checklist

**Deadline: 25 December 2026** | Form: https://forms.gle/BrRwW3gChXTW5cfLA

## Prepared in this folder
- [x] One project selected: BB84 Quantum Key Distribution
- [x] Problem statement and objectives
- [x] Quantum concepts explained
- [x] Source code and quantum circuits
- [x] Simulator experiments run and measurement results saved
- [x] Circuit diagrams and charts saved
- [x] Results analysed; challenges and limitations written
- [x] 19 tests passed
- [x] Report, viva guide and README
- [x] PowerPoint with speaker notes, and a PDF copy
- [x] Project report in Word and PDF
- [x] Colab notebook, run from start to end
- [x] AI and external resources acknowledged

## You must do these
- [ ] Compare the project with the internship handbook. **The handbook could not be opened while this project was prepared.** Check that independent projects are allowed and which level fits.
- [ ] Replace `[Your Name]` and `[Organisation]` in README.md, project_report.md, project_summary.md and slide 1
- [x] Installed on your own computer and all 19 tests passed (22 December 2026)
- [ ] Run `python src/main.py` yourself and check that the numbers match the report
- [ ] Check the AI acknowledgement in README.md, project_report.md and slide 14, and add anything else you did
- [ ] Run the notebook in Google Colab
- [ ] Read `quantum_concepts.md` and practise the viva answers
- [ ] Write "What I personally learned" in your own words
- [ ] Upload to GitHub (steps below) and add the links to project_summary.md
- [ ] Open every link in a private browser window to check that others can view it
- [ ] Submit the form before the deadline

## Upload to GitHub
1. On https://github.com create a new **public** repository called `bb84-quantum-key-distribution`. Do not add a README there.
2. Open a terminal in this project folder and run:

```bash
git init
git add .
git commit -m "BB84 quantum key distribution with Qiskit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/bb84-quantum-key-distribution.git
git push -u origin main
```

## Share from Colab
1. Upload `notebooks/bb84_experiment.ipynb` at https://colab.research.google.com and choose **Runtime → Run all**.
2. Choose **Share**, set access to **Anyone with the link: Viewer**, and copy the link.
