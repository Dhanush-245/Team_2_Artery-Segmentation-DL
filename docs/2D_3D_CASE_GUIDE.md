# CoroVision AI - 2D and 3D Case Guide

> Research prototype, not a medical device. Not for diagnosis or treatment decisions.

![CoroVision AI](guide_images/corovision-logo.png)

## About this guide

This guide covers only the two study types: a **2D X-ray angiography** case and a **3D coronary CT angiography** case. For each one it explains, from start to end, **when** to do each step, **what each section shows** and **what each button does**. Installing and starting the application, administration, the glossary and every other screen are in the separate [Instruction Guide](INSTRUCTION_GUIDE.md); references such as "Instruction Guide Part B" point there.

| Section | What you will find |
|---|---|
| 1. A 2D case from start to finish | Create the case, upload, run the analysis, read every section and viewer control, explain a candidate, measure, review and report. |
| 2. A 3D case from start to finish | Create the case, upload a volume, open the saved analysis, use the viewers, fix the mask, follow a vessel, read measurements, report. |
| 3. Who can do what | A role-by-task table. |

![Uploading and preparing 2D images.](guide_images/uploads_2d.jpg)
*The 2D upload form (also available in the case's Assets tab).*

## 1. A 2D case from start to finish (X-ray angiography)

Use this part when you have a de-identified coronary X-ray angiogram (a single image or a short run of frames) and want the artery outline, the model-flagged narrowings, the measurements and a report. It is the order of work a team follows. Each step says **who** can do it, **when** to do it, **what you click**, **what you should see** and **what it does not mean**.

> **Example file.** Use `new_2d_RCA_example.png` or `new_2d_LCA_RAO_example.png` from the example folder (public, de-identified, 512 x 512). Do not use real patient images.

![The 2D viewer with the AI overlay.](guide_images/real_2d_viewer.jpg)
*The 2D viewer with the AI overlay.*

### 2D.0. Before you start

| Check | Why | How |
|---|---|---|
| The application is open at http://127.0.0.1:8000 and you are signed in | Nothing works without a session. | Instruction Guide Part D1. |
| Your role can upload | The roles that can create cases, upload and run analysis are Administrator, Doctor, Clinician, Medical Researcher and Technician. Viewers and ML engineers cannot. | Look at the sidebar: you should see Research Cases. Data & Uploads is also in the sidebar for these roles. |
| The 2D models are installed | Analysis needs the artery and stenosis models. | The health check at /api/health shows models ready. The Model Evaluation page lists them. |

### 2D.1. Create the case

**When:** once per study. A case is the folder that holds the images, every analysis run, notes, reviews and reports for one study.

**Who:** Administrator, Doctor, Clinician, Researcher, Technician.

1. In the sidebar open **Research Cases** (Case Inventory for administrators, Case Intake for technicians). Click **Create case**, or the **+** button at the top of the sidebar.
2. **New case code:** a short pseudonym such as `2D-RCA-001`. Never a name, date of birth or hospital number.
3. **Modality:** choose **X-ray angiography**. **Anatomy:** coronary. **Intended tasks:** Artery and stenosis research.
4. **Source dataset or release:** optional, for example the dataset name. This helps later when you trace where an image came from.
5. Click **Create research case**.

**You should see:** a green "Update completed - Research case created" banner and the new case at the top of the case list. The case page has six tabs: **Overview & access**, **Assets**, **Reviews & notes**, **Analysis history**, **Open analysis**, **Reports**. The case starts as a **Draft**.

**What it does not mean:** a draft case has no image yet and no result. Creating a case does not start any analysis.

### 2D.2. Upload the image

**When:** right after creating the case, or any time you want to add another frame.

**Where (two equal ways):**
- Open the case and click the **Assets** tab. The **Upload image** form is right under the case summary, so there is no need to leave the page.
- Or open **Data & Uploads** in the sidebar, pick the case, and use the same form.

**Steps and buttons**

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| What are you uploading? - Case image preparation | Adds an image to this case for analysis. | Normal work. | Leave it selected. |
| What are you uploading? - Research dataset (researcher and administrator only) | Imports many images with annotations for evaluation. | Only for dataset work, never for one patient study. | Skip it for a normal case. |
| Drop area (Medical images and scanned PDFs) | Accepts PNG, JPEG, DICOM and scanned PDF, up to 50 MB. | To choose the file. | Drag the file in, or click to browse. |
| Frame or page selection | Chooses one frame of a multi-frame DICOM, or one page of a PDF. | Only for multi-frame files. | Pick the frame that shows the vessels filled with contrast. |
| Preprocessing profile | Standard, noise reduction, contrast enhancement, or both. | Start with Standard. Try an enhancement only if the image is very dark or noisy. | Pick it. Enhancement can blur thin vessels and is not proven to improve accuracy. |
| Optional ROI | A crop box: x, y, width, height in pixels, for example 40,50,300,300. | To remove black borders or burned-in text. | Type four numbers or leave it empty. |
| Validate and upload | Checks the file type, size and duplicates, stores the untouched original, and makes a prepared 512 x 512 copy. | When the file is chosen. | Click it. Wait for the three steps: **Select**, **Validate**, **Quality check**. |
| Validate & reprocess saved original | Re-prepares the stored original with new settings, without uploading again. | To try another profile. | Change the profile and click it. |

**You should see:** "Image validated and prepared", then a preview under **Step 3 of 3 - Quality check** with the file name, original size, spacing (usually "unavailable") and a **Preprocessing record** (profile and pipeline version). The case count of images becomes 1.

**Check at this point:** is it the right image, the right way up, with the vessels visible? If not, fix it now: later results depend on this copy.

**What it does not mean:** a passed quality check means the file is usable, not that the image is of good diagnostic quality.

### 2D.3. Run the AI analysis

**When:** after the upload, and again whenever you change the preprocessing and want a new result.

**Where:** the case's **Open analysis** tab, or **AI Analysis** in the sidebar (called Image Review for doctors and clinicians, Image Inspection for technicians, Analysis & Explainability for researchers).

1. Check the three selectors at the top: **Case**, **Study image**, **Saved analysis run**.
2. Click **Run coronary analysis** (it becomes **Run new analysis** after the first run).
3. Wait. The button says "Analyzing..." and the result appears as a new saved run. Earlier runs are never overwritten.

**What happens inside:** the app uses the prepared image, runs the artery segmentation model, finds the centerline and measures widths, runs the stenosis detector, and builds the screening label and the saved evidence. Every step is recorded with the model identity so the run can be traced later.

**You should see:** the **Combined findings** card with five tiles.

| Tile | What it tells you | What it does not tell you |
|---|---|---|
| Artery outline | Whether the model found vessel pixels. | That the outline is anatomically correct. A person must check it. |
| Vessel measurements | Whether width and centerline numbers were produced. | That they are in millimetres. Without calibration they are in image pixels. |
| Possible narrowing | How many candidate regions were saved. If all are weak it adds "below the flag score". | That any candidate is a real lesion. |
| Screening result | "Abnormal: model-flagged region" when a candidate scored at least 0.25; "Not flagged by the model" when none did; "Indeterminate" when the segmentation was too weak to say. | A diagnosis. "Not flagged" does not mean a normal vessel. |
| Severity grading | Where to find the saved measurement assessment. | A clinical grade. It is a research estimate. |

Under the tiles, **How this label is set** explains the rule and the highest raw score.

### 2D.4. Walk through every section of the analysis page

The rounded buttons under the page title (**Overview**, **Source & preprocessing**, **2D viewer**, **Stenosis candidates**, **Segmentation**, **Vessel analysis**, **Explainable AI**, **Model evaluation**, **Measurements & severity**, **Review & history**, **Reports & exports**) jump to the sections of one long page. They are links, not separate pages, and they appear as data becomes available.

| Section | When to open it | What it does for you | Things to check |
|---|---|---|---|
| Overview | First, every time. | The five tiles above and a dark strip with Study, Saved run and Calibration. | Calibration says "Not available - widths in source pixels only" unless a reviewed record supplies it. |
| Source & preprocessing | When a result looks wrong. | Shows where the image came from and every preparation step. | Case ID, image ID, source frame, pipeline version. |
| 2D viewer | To judge the result visually. | The image with switchable layers, zoom, compare and the findings inspector. | Start with **Original**, then **AI overlay**. |
| Stenosis candidates | To look at each suspected narrowing. | One card per candidate with a raw score and box position. | Click a card to see it on the image. Overlapping candidates may be the same region. |
| Segmentation | To see the size of the mask. | Mask pixel counts and scores. | A tiny mask means the artery was barely found. |
| Vessel analysis | To see the vessel tree. | Centerline length, widths, branch points, endpoints and the width profile along a chosen path. | Widths are sampled mask widths, not validated lumen diameters. |
| Explainable AI | To ask why the model flagged something. | A Grad-CAM heat map for one real candidate, with faithfulness checks. | Bright areas are not lesion labels (see 2D.6). |
| Model evaluation | To see which model made the run. | Model identity, checkpoint hash and the limits of its evidence. | The hash must match the one in Model Evaluation. |
| Measurements & severity | After you understand the candidates. | The diameter workflow: minimum and reference lumen, narrowing, research band and the reasons a number is withheld. | Read the Evidence column: it tells you why a value is exploratory or not assessable. |
| Review & history | To compare runs or reopen an old one. | Analysis history with **Earlier run** and **Later run** menus and the difference between them. | Use it after re-running with new settings. |
| Reports & exports | At the end. | Saves report versions and downloads them (2D.7). | |

### 2D.5. The 2D viewer, button by button

**Layer buttons (left column).** Click one to change what is drawn on the image.

| Button | Shows | When to use it |
|---|---|---|
| Localization | Boxes around the candidates. | To see where the candidates are at a glance. |
| Original | The image as uploaded. | To judge the raw image. |
| Processed | The prepared copy the model actually saw. | To check that preprocessing did not damage the image. |
| Artery mask | The predicted artery in colour. | To check the outline. |
| AI overlay | Mask plus candidate boxes. | The best first look. |
| Centerline graph | A thin line through each vessel with branch points. | To follow vessel paths. |
| Vessel contours | Outlines of the vessel edges, derived from the saved mask. | To check widths and edges. |
| Artery probability / Stenosis probability | A heat map of the model's confidence per pixel. | To see where the model was unsure. Bright is more confident. |
| Feature activation | Where internal model features respond. | To understand the model. Not always available. |
| Grad-CAM / Grad-CAM++ | Attribution maps. | To see what drove a finding. |
| Measure | Measure a distance on the image. | For a rough pixel distance. Click two points. |

A layer that is missing from the list was not saved for this run.

**Controls under the image**

| Control | What it does | How to use it |
|---|---|---|
| Zoom out / Zoom in / zoom menu (Fit, 150%, 200%, 300%) | Changes the size. | Click, or use the mouse wheel. |
| Reset view | Back to the default. | Click when lost. |
| Fit image to screen | Fits to the panel or goes large. | Click. |
| Pan | Moves a zoomed image. | Drag the image. |
| Split compare (Compare with) | Shows a second layer to the right of a divider. | Pick the right-hand layer and drag the divider to compare, for example Original against AI overlay. |
| Overlay opacity | Fades the overlay. | Drag the slider. |

**Candidates in the inspector.** Click a candidate to see its raw model score, box in prepared and source pixels, mask area and vessel association. **Clear selection** removes the highlight. The inspector always repeats: a model candidate is not a confirmed lesion.

### 2D.6. Explainable AI for one candidate

**When:** when you want to know what part of the image the model used. It does not prove the finding is right.

| Control | What it does | How to use it |
|---|---|---|
| Explanation target | Chooses the candidate to explain. | Pick one. |
| Method | Grad-CAM or Grad-CAM++. | Pick one. |
| Limit to the candidate's predicted mask | Keeps the heat inside the candidate. | Tick it to reduce spill-over. |
| Show candidate box | Draws the box on the heat map. | Tick it. |
| Generate | Creates and saves the explanation. Needs analysis or review access. | Click and wait for "Saved". |
| Compare Grad-CAM methods | Shows both methods together. | Click it in the Explainable AI stage. |
| Deletion and Insertion | Faithfulness checks: does removing or adding the bright area change the model's output as expected? | Read the result. |
| Model randomization | Checks the heat map changes when the model weights are scrambled. | Read the result. |

Bright means "the model looked here". It is not a lesion label, a severity or a probability of disease.

### 2D.7. Measure, review and report

1. **Measurements & severity.** The app assesses every compatible saved run automatically. A row shows Candidate, Likely segment, Vessel path, Minimum lumen, Reference lumen, Research severity, Narrowing and Evidence. Values tagged **exploratory** or **exploratory - quality gate failed** are rough mask-width estimates and are not reliable. A value shown as Unavailable or Not assessable is the honest answer when the evidence is not good enough.
2. **Calibrated measurement (optional).** If you have reviewed millimetre values from a trusted source, record them in the form: Candidate, Minimum local diameter (mm), Reference diameter (mm), Measurement frame, Reference segment identity, Protocol identifier, Calibration evidence and Source, then tick that you reviewed the reference segment. Save. Only a reviewed record with a passed quality gate is shown as a reviewed measurement.
3. **Research protocol.** **Record researcher authorization** switches on the experimental research grading for researchers and administrators; **Deactivate research protocol** switches it off. It is research only and not clinical.
4. **Severity Review (Doctor, Clinician, Administrator).** Open **Severity Review**, find the case (search or filter by state: Awaiting review, Reviewed, Needs more evidence), click **Open evidence & assessment**, choose the **Evidence run**, a **Review outcome** and an **Assessed severity**, add notes and save. This is the human assessment. The AI never assigns a clinical grade.
5. **Mask corrections (optional).** In **Reviewer mask corrections**, use **Paint foreground** and **Undo pixel**, give a **Correction reason** and save. The original prediction is always kept.
6. **Reviews & notes tab.** Post de-identified notes (General, Image quality, Model finding, Clinical review). Submit the reviewed report for approval; an approver can approve or **Request changes**.
7. **Reports & exports.** Choose the case and run, click **Save new report version**, then download **PDF**, **CSV**, **JSON** and the **Evidence ZIP**. Each version is kept. The ZIP lists every file with a hash so the evidence can be checked.

### 2D.8. Come back later

Open the case, then **Analysis history**. Every run, review and report version is still there. You can also share the case with a colleague: on **Overview & access**, use **Assign case access** (Read, Review, or Edit and upload).

### 2D.9. What the 2D result can and cannot tell you

- It can: show where the model found vessel pixels, list regions the detector scored, give uncalibrated pixel widths and keep a traceable record.
- It cannot: confirm a lesion, give a calibrated narrowing in millimetres without reviewed calibration, replace a doctor, or say a vessel is normal.
- Model evidence: the 2D detector was trained on ARCADE only; the protected test F1 is about 0.40 with many false positives. Never quote a candidate score as a probability.

### 2D.10. 2D problems and what to do

| What you see | Likely cause | What to do |
|---|---|---|
| No Data & Uploads or no upload form | Your role cannot upload (Viewer, ML Engineer) or the case is read-only for you. | Ask the owner or an administrator for edit access. |
| Upload rejected | Wrong type, over 50 MB, duplicate, or corrupt. | Use PNG, JPEG, DICOM or a scanned PDF and try again. |
| "Run coronary analysis" is greyed | No image, or analysis is unavailable on this install. | Upload first; check the models in Model Evaluation. |
| Screening "Not flagged" but a candidate is listed | The candidate scored below 0.25. | Read **How this label is set**. It is working as designed. |
| Vessel path Unavailable | The measurement method could not match the candidate to a single vessel. | Read the Evidence column. Do not trust a number the page marks exploratory. |
| Likely segment says Model not installed | The vessel-segment model is not loaded in this container. | Start with the segments overlay (see Instruction Guide Part B) if you need it. |

## 2. A 3D case from start to finish (coronary CT angiography)

Use this part when you have a de-identified coronary CTA scan as a volume (NIfTI, or a DICOM series) and want a vessel segmentation, 3D views, centerline paths, candidate narrowings, measurements and a research report. 3D work is slower and heavier than 2D, so check the file before you upload.

> **Example files.** `new_3d_coronary_CTA_ASOCA_diseased_15.nii.gz` (330 x 330 x 224 voxels, 0.6 x 0.6 x 0.625 mm, 29 MB) or `example_3d_coronary_CTA.nii.gz` (512 x 512 x 321, 63 MB). The 3D page stays honest: results are research estimates, not clinical findings.

![Uploading a 3D CTA volume.](guide_images/uploads_3d.jpg)
*The 3D volume upload.*

![Linked axial, sagittal and coronal views with the segmentation.](guide_images/v3d_viewer.jpg)
*The linked 3D and slice viewer.*

### 3D.0. Before you start

| Check | Why | How |
|---|---|---|
| The 3D model is installed | The page says so if it is missing and does not fake a run. | The health check shows 3D ready; Model Evaluation lists "ImageCAS 3D U-Net". The Docker command includes the 3D overlay (see Instruction Guide Part B). |
| Your role can upload | Administrator, Doctor, Clinician, Medical Researcher and Technician can upload and run 3D. Viewers and ML engineers cannot. | Look for the upload form in the case's Assets tab. |
| The file fits | NIfTI (.nii or .nii.gz), in millimetres, de-identified, at most 32 million voxels and 384 MB. DICOM: a complete single series. | Check the shape. A 512 x 512 x 224 scan is 58.7 million voxels and is too large: resample it first. |
| It is a real CT in Hounsfield units | The model expects original CT numbers, not a normalised or enhanced export. | You will confirm this with a tick box. |

### 3D.1. Create the case

Same as step 2D.1, but choose **Modality: CTA** and **Anatomy: coronary** (or aorta for the aorta workflow). The case page and tabs are the same. A CTA case shows "3D volume workflow" in the case list.

### 3D.2. Upload the volume

**When:** after creating the case.

**Where:** the case's **Assets** tab (the 3D volume workspace appears under the case summary), or **Data & Uploads**.

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| Research volume workflow | Model analysis of one volume. | Normal work. | Leave it selected. |
| Research dataset (researcher and administrator) | Imports many volumes with references. | Dataset work only. | Skip it. |
| Original de-identified coronary CTA volume (Choose File) | Picks the .nii, .nii.gz or a ZIP of DICOM. | To add the scan. | Click Choose File. |
| Or select a complete DICOM series | Picks all files of one DICOM series. | When you have DICOM files. | Select every file of the series. |
| I confirm original Hounsfield-unit CT intensities | Records that the data are real CT numbers. | Required. | Tick it. |
| Confirm research-only use | Records that this is research, not care. | Required. | Tick it. |
| Run 3D segmentation | Uploads, validates and starts the model. | When the file and both boxes are ready. | Click it. |
| Volume upload progress | Shows the upload. | While waiting. | Wait for it to finish. |
| Optional ROI x,y,z,width,height,depth | Crops the volume. | To limit large scans. | Six numbers, for example 0,0,0,64,64,32. |
| Optional target spacing x,y,z (mm) | Resamples. Blank keeps the original spacing. | To change voxel size. | For example 1,1,1. |
| Optional median denoising / local contrast | Preparation filters. | Only if you really need them. | Tick. Enhancement can alter fine vessels. |
| Optional categorical mask / fixed reference | Adds a label mask or a registration reference. | For preparation exports only. | Choose the file. These are not model inference. |
| Source validation checklist | Shows which checks passed. | Before and after the run. | Read it. |

**The job:** the status goes **queued**, **running**, **completed**. On a CPU-only machine this can take minutes. You can leave the page and come back: the run is saved in **3D analysis history** and **Saved runs for this case**.

**What it does not mean:** completed means the model finished, not that the segmentation is right.

### 3D.3. Open the saved 3D analysis

Open the case's **Open analysis** tab (or **AI Analysis**). Choose the **Saved analysis run**, then **Open saved 3D analysis**. The page is one long CTA workspace with section buttons: **Overview**, **Source & preprocessing**, **3D & MPR viewer**, **Segmentation**, **Vessel analysis & CPR**, **Stenosis candidates**, **Measurements**, **Severity**, **Model evaluation**, **Explainable AI**, **Review & history**, **Reports & exports**.

| Section | When to open it | What it does for you | Things to check |
|---|---|---|---|
| Overview | First. | Model, source size, segmentation status, number of paths, candidates, estimated narrowing and severity text. | A banner marks synthetic test volumes as "not a medical scan". |
| Source & preprocessing | Before trusting anything. | The validation checklist: source type, geometry, preparation and mask alignment. | Every line should say Checked. |
| 3D & MPR viewer | To inspect the result. | Linked slice views plus a 3D vessel surface (3D.4). | Compare the mask with the raw scan. |
| Segmentation | To clean the mask. | Lists predicted components and lets a reviewer exclude or paint (3D.5). | Tiny pieces outside the heart are usually not vessels. |
| Vessel analysis & CPR | To follow a vessel. | Centerline paths and the straightened view (3D.6). | Artery names need reviewer identification. |
| Stenosis candidates | To find narrowings. | A list of candidates along the paths. | A candidate needs enough centerline on both sides and a stable reference. |
| Measurements | To read numbers. | Minimum and reference diameter and area, narrowing and the quality gate (3D.7). | Open the quality details. |
| Severity | After measurements. | Research severity text. | It always says expert review is required. |
| Model evaluation | If you have an expert mask. | Dice, IoU, HD95 and ASSD against a reference you attach. | Cohort numbers are separate from this scan. |
| Explainable AI | For attribution. | Volumetric Grad-CAM of the vessel segmentation. | See 3D.8. |
| Review & history | To return later. | All runs, reviewer edits and history. | |
| Reports & exports | At the end. | Create report, preview and download (3D.9). | |

### 3D.4. The 3D & MPR viewer, button by button

MPR means multiplanar reformation: the same scan shown in three directions.

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| Viewer layout - Four panels / Single plane | Four linked views (axial, coronal, sagittal and 3D), or one big plane. | Four for orientation, single for detail. | Click one. |
| Slice direction | Axial, coronal or sagittal in single-plane mode. | To change the plane. | Choose. |
| Slice position, Previous slice, Next slice | Scrub through the volume. | To search for the vessel. | Drag, click, or use the arrow keys (Shift moves ten). The mouse wheel also moves slices. |
| Crosshair | Marks the same point in every panel. | To locate a spot. | Click in any panel. Double-click resets the pan. |
| Zoom in, Zoom out, Fit slice, zoom all panels, Reset zoom and crosshair | Zoom and reset. | For detail. | Click. |
| Mask overlay opacity, Attribution overlay opacity | Fade the predicted mask or the explanation. | When one hides the other. | Drag the sliders. |
| Show original CTA | Hides the mask to show the raw scan. | To check the mask. | Toggle it. |
| Rendering: Window (W), Level (L), preset menu | Brightness and contrast of the CT. | To see vessels (Coronary CTA preset) or soft tissue. | Choose a preset or type W and L. |
| Slice PNG | Downloads the slice. | To keep an image. | Click. |
| 3D surface: View direction (Angled, Anterior, Lateral, Superior), Rotate left or right, Tilt up or down, Zoom, Fit vessel surface | Turns and zooms the vessel model. | To see the shape. | Click arrows or drag. Double-click resets. **Retry** reloads a failed surface. |
| 3D surface opacity, Floor grid, Largest connected component, Disconnected fragments | Display options. | To judge fragments. | Tick or drag. |

### 3D.5. Segmentation: clean up the mask (Doctor, Clinician, Administrator with review access)

1. The list shows each predicted **component** with its voxel count and centre.
2. **Show in views** moves the viewers to that component. If it is clearly not a coronary vessel, tick **Exclude**.
3. For a voxel fix, click a slice to place the crosshair, then **Paint crosshair voxel** or **Erase crosshair voxel**. **Undo last voxel** removes the last queued edit.
4. Type a **Reason for the correction** and save. The original model mask is never changed; every save is a new version under **Saved versions**.

Reviewers who lack review access see the data but not the save buttons.

### 3D.6. Vessel analysis and the curved view (CPR)

**When:** to follow one vessel from end to end and measure along it.

| Control | What it does | How to use it |
|---|---|---|
| Path | Picks one extracted centerline path. | Choose a path. |
| Straightened vessel | Shows the vessel flattened along its length. | Read it; enlarging does not add detail. |
| Rotation about the vessel axis | Rotates the cut plane. | Drag the slider. |
| CPR mask overlay opacity, Display proportions, Preserve physical proportions, Expand path to panel width | Display options. | Choose what reads best. |
| Width profile | Mask width (mm) along the path. | Read it. |
| CPR PNG | Downloads the image. | Click. |
| Minimum position (mm), Reference position (mm) | Mark where the narrowest point and a healthy reference are. | Click or type. Reviewers only. |
| Decision - Accept as vessel / Uncertain / Reject (not a vessel path) | Judges the path. | Choose one. |
| Artery | Names the vessel (or Not named). | Pick if you can identify it. |
| Notes, Clear markers | Add a note or clear your markers. | Use as needed. |

Saving creates a new reviewer version. It does not change the model's output.

### 3D.7. Candidates, measurements and severity

1. **Stenosis candidates:** pick a candidate, then **View in MPR + 3D** or **Open CPR at selection**. A yellow marker is the crosshair, orange is the selected path.
2. **Measurements:** for each candidate you see minimum diameter, mean reference diameter, diameter narrowing, lumen area, area narrowing and a research grade. Diameter is derived from the section area (2 x the square root of area over pi), not a caliper reading. Open **Quality, areas, sensitivity and technical details** to see whether the numbers can be trusted.
3. **Candidate cross-section comparison** and **3D measurement locations** show the cut at three numbered places along the path on the predicted mask (not the CT).
4. If no path meets the strict rules (enough centerline on both sides, a stable reference, and at least 25 percent narrowing on perpendicular cross-sections), the page says so and lists only **exploratory path estimates**.
5. **Severity:** research text only. Never a clinical grade. "Awaiting an eligible measurement assessment" is a valid answer.

### 3D.8. Explainable AI and evidence

- **Explainable AI** makes a 3D Grad-CAM of the vessel segmentation. In the recorded ten-case ImageCAS re-test the deletion and insertion checks passed for Grad-CAM and Grad-CAM++ on all ten cases. The 3D randomisation check has not been run, and ASOCA results were mixed. Treat it as supporting evidence only.
- **Model evaluation:** to score this scan, attach a **Source-aligned reference mask** (binary NIfTI, labels 0 and 1, same shape, affine and millimetre units, up to 32 MiB), fill **Reference provenance**, tick both confirmations and save. You then get Dice, IoU, HD95 and ASSD for this scan.

### 3D.9. Report and come back

1. Click **Create report** (or open Reports & Exports on this run).
2. **Generate new version**, then **Preview PDF** (use Previous page, Next page and Close preview).
3. Download **PDF**, **CSV**, **JSON** and the **Evidence ZIP**. **Advanced export details** shows the file hashes.
4. Later, open the case, **Analysis history** or **Saved runs for this case** and **Open analysis viewer**. The run, reviewer edits and report versions are still there.

### 3D.10. What the 3D result can and cannot tell you

- It can: outline vessel-like structures, show them in three views and in 3D, extract centerlines, measure mask-based diameters and areas, and keep a traceable record.
- It cannot: confirm stenosis, replace an expert, identify artery names by itself, or give a validated severity.
- Model evidence: ImageCAS validation Dice is about 0.79 on a 128-voxel prepared grid. The external ASOCA Dice is about 0.36 with HD95 about 21.5 mm, a different cohort and grid, so the two numbers must not be compared.

### 3D.11. 3D problems and what to do

| What you see | Likely cause | What to do |
|---|---|---|
| Upload form missing | Your role cannot upload, or you have read-only access. | Ask the owner for edit access. |
| "Volume analysis is unavailable" | The 3D model file is not installed or the 3D overlay was not used. | Install the model and start with the 3D compose overlay. |
| Upload rejected | Over 384 MB, over 32 million voxels, not in millimetres, or an incomplete DICOM series. | Resample or crop, or select the whole series. |
| Empty vessel mask on a real scan | The scan may not be a coronary CTA, or the field of view misses the heart. | Check the original scan and the Source checklist. |
| A "synthetic geometry test" banner | The run used a generated test volume. | Upload a real de-identified CTA. |
| Slow run | CPU only. | Wait; the run is saved and can be reopened. |

## 3. Who can do what (summary)

| Task | Admin | Doctor | Clinician | Researcher | Technician | Viewer | ML Engineer |
|---|---|---|---|---|---|---|---|
| Create a case | Yes | Yes | Yes | Yes | Yes | No | No |
| Upload 2D images | Yes | Yes | Yes | Yes | Yes | No | No |
| Upload 3D volumes | Yes | Yes | Yes | Yes | Yes | No | No |
| Run 2D or 3D analysis | Yes | Yes | Yes | Yes | Yes | No | No |
| Research dataset import | Yes | No | No | Yes | No | No | No |
| Severity Review and clinical notes | Yes | Yes | Yes | No | No | No | No |
| Export reports | Yes | Yes | Yes | Yes | No | No | No |
| View assigned cases | Yes | Yes | Yes | Yes | Yes | Yes | No |
| Model Evaluation | Yes | No | No | Yes | No | No | Yes |
| Administration and Operations | Yes | No | No | No | No | No | No |

Upload and analysis also need case ownership or edit access, and your administrator can add or remove grants. The server checks every action again.
