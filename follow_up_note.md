# Follow-up note: why the Phase 2 proposal looks the way it does

Written 19 Dec 2026. It explains the choices behind `proposal/proposal_pm.docx` and `CHECKLIST.md`.

## 1. Why the proposal adds a custom CNN

The Phase 2 brief asks for two things your notebook does not have yet:

- "CNN model development": a CNN that you design.
- "Comparison with at least one transfer learning model".

The notebook only has ResNet-50 with ImageNet weights. That is a transfer-learning model. So the missing piece is a CNN trained from scratch. With both, the comparison the brief asks for is possible. This is why the proposal has six models: 2 architectures × 3 inputs (optical, radar, fused).

## 2. Why the proposal keeps the optical / radar / fused question

The brief says you may update the Advanced Research Methodologies proposal. Keeping the same question means the existing results, figures and notebook still count. The new parts (custom CNN, RQ3, H4) sit on top of it.

## 3. Why the code section says "still to do"

The proposal describes the plan. The notebook does not do all of it yet. I checked `land_cover.ipynb` and `artifacts/v15/artifacts/`. These items are not in the notebook:

- custom CNN
- confusion matrix
- classification report
- Grad-CAM
- ROC curves

These are required, or encouraged, by the brief. The checklist lists them as unticked so you can see the gap.

## 4. Why the pilot scores are in the proposal

The only real results so far come from a 1-seed, 3-epoch run (Kaggle v15): micro-F1 0.7228 (optical), 0.6589 (radar), 0.7243 (fused). The proposal uses them as a pilot and says they are not final. Final numbers should come from the 30-epoch, 3-seed GPU run in `todo_note.pdf`.

## 5. Why some links are placeholders

- **Zenodo DOI:** it only exists after you publish a tagged GitHub release. I did not invent one.
- **Kaggle notebook link:** taken from `kaggle_push/kernel-metadata.json`. The notebook is private now, so the link will not work for the grader until you make it public.

## 6. Why the checklist has a front-end section

The brief says SE students must also build a front end. Your course code is SE01, so I assumed this applies to you. If it does not, delete section C of `CHECKLIST.md` and section 4.10 of the proposal.

## 7. Suggested order of work

1. Run the final 30-epoch, 3-seed training on Kaggle GPU.
2. Add the custom CNN, confusion matrices and classification report.
3. Add Grad-CAM and ROC curves if time allows.
4. Write the README, LICENSE and requirements; make the repo public.
5. Tag a release, get the Zenodo DOI, update the proposal.
6. Submit on Teams before 22 Dec 2026, 22:59.
