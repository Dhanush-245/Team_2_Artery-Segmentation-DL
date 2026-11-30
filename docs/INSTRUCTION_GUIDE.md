# CoroVision AI - Instruction Guide

> Research prototype, not a medical device. Not for diagnosis or treatment decisions.

![CoroVision AI](guide_images/corovision-logo.png)


## Start here

CoroVision AI is a research workspace for coronary artery segmentation, suspected stenosis (narrowing) localization, explainability and reporting. It handles two kinds of studies: **2D X-ray angiography (XCA)** images and **3D coronary CT angiography (CTA)** volumes. It also has a 3D aorta workflow for CTA and CT.

> **Important.** **Research prototype, not a medical device.** The AI outlines vessels and flags regions for a person to review. It does not diagnose, it does not give a validated stenosis grade, and it is not medical advice. Use only public or properly de-identified images.


### Who this guide is for

- **A new developer or evaluator** who wants to download the project, start it and try every feature.
- **A researcher, doctor, technician or student** who has been given a login and wants to know what each screen and button does.
- **An administrator** who sets up the installation, invites users and watches its health.


### How the guide is organised

| Part | What you will find |
|---|---|
| A. Get the code | Prerequisites and cloning the project from GitHub. |
| B. Start with Docker | Configure, build and start the application, create the first administrator and check that it is healthy. |
| C. Add the required files | Model files, settings, optional Google sign-in and email, and what formats you can upload. |
| D. First sign-in and navigation | Signing in, the top bar, the sidebar and what each role can see. |
| E. The whole workflow | A one-page picture of how a study moves through the application. |
| F. Section-by-section reference | Every section, tab and button, with what it does, when to use it and how. |
| G. Complete 2D walkthrough | A numbered run through an X-ray angiography study. |
| H. Complete 3D walkthrough | A numbered run through a coronary CTA volume. |
| I. Administration | Users, roles, case access, audit log and the Operations console. |
| J. Help | Glossary, troubleshooting and responsible use. |
| K. Complete control reference | Every remaining button, menu, field and panel: notification bell, Model Evaluation views, Evaluation Explorer, Experiment Lab, 2D and 3D viewer controls, case workflow, administration and the Operations console. |
| L. A 2D case start to finish | Create, upload, analyse, read every section, review and report, with when to use each step. |
| M. A 3D case start to finish | The same for a coronary CTA volume: upload, viewers, segmentation fixes, CPR, measurements, reports. |
| N. Who can do what | A role-by-task table. |

> **Tip.** Every button table in this guide has four columns: **Button** (the exact label on screen), **What it does**, **When to use it** and **How to use it**. Screenshots come from a demonstration installation. Case codes and numbers on your screen will differ.


## Part A. Get the code from GitHub


### A1. What you need first

| Item | Why | Check it works |
|---|---|---|
| Git | Downloads the project. | git --version |
| Docker Desktop (or Docker Engine with Compose) | Runs the whole application in one container. Recommended. | docker --version  and  docker compose version |
| Python 3.11 to 3.13 | Runs the setup helper scripts (they only need standard Python). | python3 --version |
| 4 GiB free disk, 8 GiB RAM recommended | The image with the research models is large. | Docker Desktop settings show memory |
| A web browser | Chrome, Edge, Firefox or Safari. | - |
| Node.js 20+ and npm (only if you run without Docker) | Builds the web interface in local development. | node --version |


### A2. Clone the repository

The working branch is called **lingareddy-dhanush**. The branch **review** holds the same code. Do not use **main**: it only holds the licence file.

```bash
git clone --branch lingareddy-dhanush https://github.com/springboardmentor01092s-tech/Team_2_Artery-Segmentation-DL.git
cd Team_2_Artery-Segmentation-DL
```

1. Open a terminal (Terminal on macOS, PowerShell or Git Bash on Windows).
2. Move to the folder where you want the project, for example your Desktop.
3. Paste the clone command above and press Enter. Wait until it finishes.
4. Run the second line to move into the new folder. All later commands are run from here.


### A3. What is inside the folder

| Folder or file | What it is for |
|---|---|
| backend/ | The server (FastAPI): accounts, cases, uploads, analysis, reports. |
| frontend/ | The web interface (React and TypeScript) and its tests. |
| ml/ | Shared preprocessing code, model release records and settings. |
| scripts/ | Helper scripts: configure.py, preflight.py, setup_local.py, run_local.py, check_local.py. |
| docs/ | Detailed guides (quick start, administrator access, 3D inference, explainability and more). |
| compose.yaml | The Docker Compose recipe. Extra files (compose.3d.yaml and others) add optional parts. |
| Dockerfile | How the application image is built. |
| README.md | Short overview of the project. |

> **Important.** Cloning does **not** download trained model weights, datasets or anyone's accounts and images. Those are separate on purpose. Part C explains how to add the models.


## Part B. Start the application with Docker

Docker packages the server, the web interface and the 2D models into one container, so every computer behaves the same. Follow these steps in order from the project folder.


### B1. Create your private settings

```bash
python3 scripts/configure.py
```

This creates a file named **.env** holding a randomly generated secret (JWT_SECRET) that signs login sessions, plus the port (8000) and the allowed web address. It never prints the secret and refuses to overwrite an existing .env.

> **Important.** Never commit or share the .env file. If you delete it and make a new one, everyone is signed out.


### B2. Run the read-only preflight check

```bash
python3 scripts/preflight.py
```

This checks Docker, free disk space and the configuration, and prints a list of OK or problem lines. It changes nothing and starts no training. Fix anything it reports before continuing.


### B3. Build and start

```bash
docker compose up --build -d
```

1. The first build takes several minutes. It installs the 2D artery and stenosis models after checking their fixed hashes.
2. -d means the application keeps running in the background.
3. Check that it started: docker compose ps. The service should say healthy after a short while.


### B4. Check that it is ready

```bash
curl -fsS http://127.0.0.1:8000/api/health/ready
```

A healthy answer starts with **"status":"ready"** and lists the 2D model as available. The 3D model shows as unavailable until you add its file (Part C).


### B5. Create the first administrator

```bash
docker compose exec app python -m app.cli create-admin
```

1. The command asks for an email and a strong password. Type them in the prompt. They are never stored in your command history.
2. It refuses to create a second initial administrator.
3. Open **http://127.0.0.1:8000** in your browser and sign in with that email and password.
4. On the first sign-in the system asks you to **enrol an authenticator app** (a time-based code, as used by Google Authenticator or similar). Scan the QR code and type the 6-digit code.
5. Then open **User Management** and invite the rest of your team (Part I).

> **Tip.** The Docker setup is **invitation-only**: nobody can create an account without an invitation from an administrator. Demo accounts exist only in the separate local development mode.


### B6. Where your data lives, and how to stop and restart

| Action | Command | What happens to data |
|---|---|---|
| Stop | docker compose stop | Data is kept. |
| Start again | docker compose start | Everything comes back as it was. |
| Restart after changing settings | docker compose up -d | Data is kept. |
| Update to a newer version | git pull  then  docker compose up --build -d | Data is kept in the Docker volume. |
| Look at logs | docker compose logs -f app | Press Ctrl+C to stop watching. |
| Remove containers but keep data | docker compose down | The data volume stays. |

> **Important.** Do not run **docker compose down -v** unless you want to delete the database and all uploaded files. The -v flag removes the data volume.


### B7. Alternative: run without Docker

```bash
python3 scripts/setup_local.py
python3 scripts/run_local.py
```

This installs the backend, builds the web interface and serves everything at http://127.0.0.1:8000. Use **python3 scripts/check_local.py** in a second terminal to verify it. Add **--demo** to setup to create sample accounts for the seven roles (their passwords are saved only in the ignored file backend/demo-credentials.json). Demo mode is for a local computer only.


## Part C. Add the required files and settings


### C1. The 2D models (artery and stenosis)

The Docker build installs these automatically. To install by hand, download **CoroVision_application_mask_models_v1.zip** (276 MB) from the GitHub release page named **corovision-mask-models-v1**, check that its SHA-256 starts with **bd780e66**, and run:

```bash
python3 scripts/setup_local.py --with-ai --model-archive /path/to/CoroVision_application_mask_models_v1.zip
```

The installer checks every file hash and refuses a wrong package. For Docker with an already downloaded ZIP, put it alone in a folder as **models.zip** and build with **--build-context model_archive=/folder** (see docs/FRESH_CLONE_SETUP.md).


### C2. The 3D coronary CTA model

The 3D model file is supplied separately because it is large. Without it the 3D page shows a clear message instead of results. Place the file **imagecas128.pt** in **models/volume_release/**, then start Docker with the extra recipe:

```bash
docker compose -f compose.yaml -f compose.3d.yaml up -d --build
```

You can point to another folder with the variable COROVISION_VOLUME_MODEL_DIR. The file is mounted read-only. Its SHA-256 is pinned in ml/releases/imagecas_3d_128.json and checked before use.


### C3. Settings you may want (in the .env file)

| Setting | What it does |
|---|---|
| JWT_SECRET | Secret that signs sessions. Generated for you by configure.py. |
| COROVISION_PORT | The port the app listens on. Default 8000. |
| CV_CASE_VISIBILITY=shared | Lets the whole team see all cases (view only). Default is that people see only their own and assigned cases. |
| GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET | Turns on Sign in with Google (see C4). |
| OAUTH_REDIRECT_BASE | The web address Google returns to, for example http://127.0.0.1:8000. |
| SMTP_HOST, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD, SMTP_FROM | Email settings for password-reset messages. |
| OPS_ALERT_WEBHOOK_URL | Optional Slack, Discord or Teams address that receives operations alerts. |
| OPS_MONITOR=1 | Turns on the background health monitor shown in Operations. |
| DATABASE_URL | Use PostgreSQL instead of the default SQLite file. |


### C4. Google sign-in (optional)

A fresh clone cannot use Google sign-in until you create your own Google credentials. This is a Google requirement, not a project fault.

1. In Google Cloud Console create an OAuth client of type **Web application**.
2. Add the **Authorized JavaScript origin** http://127.0.0.1:8000 (and your real domain later).
3. Add the **Authorized redirect URI** that your installation uses. It is built from OAUTH_REDIRECT_BASE, so check docs/AUTH_SETUP.md for the exact path.
4. Copy the client ID and secret into the .env file as GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET.
5. Restart: docker compose up -d. The **Continue with Google** button on the sign-in page now works.
6. Google asks the person to give consent. That step is theirs to do; nobody can do it for them.


### C5. What you can upload

| Study type | Accepted files | Notes |
|---|---|---|
| 2D X-ray (XCA) | PNG, JPEG, DICOM (including multi-frame), scanned PDF | Pick the right frame or page. Scanned PDFs need Poppler installed. |
| 3D CTA or CT volume | NIfTI (.nii or .nii.gz), a ZIP of a DICOM series, or a set of DICOM files | Upload the original Hounsfield-unit CT, not a prepared or normalised export. |
| Reference mask (optional) | Binary PNG for 2D, NIfTI for 3D | Must match the source geometry exactly. |

> **Important.** Upload only de-identified images. Never type names, dates of birth or other personal details in any field.


## Part D. First sign-in and finding your way around

![The sign-in page.](guide_images/login.jpg)
*The sign-in page.*


### D1. Signing in

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Continue with Google | Signs you in with a Google account. | When your administrator has set up Google (Part C4). | Click it, choose the account, approve. You return to the app. |
| Username or email / Password | Your account details. | Always. | Type them. The eye button shows or hides the password. |
| Remember me | Keeps you signed in after a page reload until the session expires. | On your own computer only. | Tick it before signing in. |
| Forgot password? | Starts a reset by email. | When you cannot remember the password. | Needs the email settings from C3. |
| Sign in | Submits your details. | After typing them. | Click or press Enter. If your account uses an authenticator app, type the 6-digit code next. |
| Sign up | Asks for a new account. | Only if your installation allows it. | In the Docker setup you need an invitation instead. |


### D2. The top bar

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Logo (CoroVision AI) | Returns to your dashboard. | When you are lost. | Click it. |
| Search (Cmd+K or Ctrl+K) | Jumps to any section or case by name. | To open a case quickly. | Press the keys, type a few letters, press Enter. |
| Bell | Shows notifications such as finished analyses or alerts. A red number means unread items. | To see what needs you. | Click it, then click a notification to open it. |
| Sun / moon switch | Switches between light and dark colours. | To suit your room or eyes. | Click the side you want. |
| Collapse sidebar (left panel icon) | Makes the left menu narrow. | To get more room for images. | Click again to widen. |
| + (New case) | Opens the Create case form from anywhere. | To start a study. | Click it. See Section F2. |
| Your name at the bottom left | Opens your account menu. | To sign out or open settings. | Click it. |


### D3. The sidebar by role

The sidebar only lists what your role may use. If a section is missing, your role does not include it. Ask an administrator if you need more.

| Role | Sections in the sidebar |
|---|---|
| Administrator | Administration Overview, Case Inventory, Data & Uploads, Severity Review, AI Analysis, Model Registry, Explainable AI, Reports, User Management, Roles & Permissions, Case Access, Audit Logs, Operations, Profile & Settings |
| Medical Researcher | Research Overview, Research Cases, Data & Uploads, Analysis & Explainability, Model Evaluation, Explainable AI, Reports & Exports, Profile & Settings |
| Doctor / Clinician | Clinical Overview, Research Cases, Data & Uploads, Severity Review, Image Review, Explainable AI, Review Reports, Profile & Settings |
| Technician / Data Operator | Dashboard, Case Intake, Data & Uploads, Image Inspection, Explainable AI, Reports, Profile & Settings |
| ML Engineer | ML Overview, Model Evaluation, Profile & Settings |
| Viewer / Student | Dashboard, Assigned Cases, Profile & Settings |

> **Tip.** Seeing a section does not always mean you can do everything in it. Buttons you are not allowed to use are hidden or greyed out, and the server checks every action again.


## Part E. The whole workflow in one page

| Step | Where | What happens |
|---|---|---|
| 1 | Cases > Create case | Register a de-identified study: code, modality (XCA or CTA), anatomy, task. |
| 2 | Data & Uploads | Upload the image (2D) or volume (3D). The app checks the file and prepares a copy. The original is always kept. |
| 3 | Analysis page | Run the analysis. The model outlines the arteries and proposes suspected narrowings. |
| 4 | Analysis page, viewer | Look at the original, mask, overlays, centerline, candidates and measurements. |
| 5 | Explainable AI | See which image areas the model relied on, and the checks that test whether the map is trustworthy. |
| 6 | Severity Review | A doctor records their own decision and notes. This is separate from the AI output. |
| 7 | Reports & Exports | Save an immutable report version and download PDF, CSV, JSON or an Evidence ZIP. |
| 8 | Case, Analysis history | Reopen any saved run later. Nothing is overwritten. |

> **Tip.** Supported study types: XCA + coronary (2D), CTA + coronary (3D), CTA + aorta and CT + aorta (3D). Other combinations are refused when you create the case, because no model is connected for them.


## Part F. Section-by-section reference

Section names change a little by role (for example Cases is called Case Intake for technicians). The content is the same.


### F1. Overview (dashboard)

![The research overview.](guide_images/overview.jpg)
*The research overview.*

Your landing page. It shows counts and shortcuts for what you may open: cases, images, analyses, items awaiting review, recent analyses and processing status.

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Create a case | Opens the Create case form. | To begin a new study. | Click it and fill the form (F2). |
| View cases | Opens the case list. | To find an existing study. | Click it. |
| AI Analysis | Opens the analysis page. | To run or review a model result. | Click it. |
| Reports | Opens the Reports hub. | To download reports. | Click it. |
| Model Evaluation | Opens recorded model results. | To see measured performance. | Click it. |
| Quick action cards (Create a case, Browse studies, Review analysis, Reports & exports, Model evaluation) | Same shortcuts as above, with a short description. | Whichever matches your task. | Click a card. |
| View all | Opens the full list behind a panel. | When the panel shows only a few rows. | Click it. |
| All cases / Awaiting review / Reviewed / Other | Filters the study library by state. | To narrow the list. | Click a filter, click again for All. |
| Search by case code | Filters cases as you type. | To find a case fast. | Type part of the code. |
| Open model workspace / Open cases / Open shared viewer / Open reports | Go to that section. | From the Research findings panel. | Click one. |

Administrators also see governance cards (User Management, Roles & Permissions, Access Requests, Model Governance, Audit Logs, Security & Configuration). Each has an **Open administration** button. Viewers see only a short message and **View assigned cases** or **Open case details**. ML Engineers see model lifecycle cards and **Open model workspace**.


### F2. Cases (Research Cases, Case Intake or Case Inventory)

A case is one study and everything about it: images, runs, notes, reviews and reports. Nothing is analysed without a case.

![Creating a case.](guide_images/create_case.jpg)
*Creating a case.*


#### Creating a case

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Create case | Opens the Create case panel. | To register a new study. | Click it on the Cases page or use the + at the top left. |
| New case code | A short label that identifies the study. | Always. Use a code, never a person's name. | For example ARCADE-001. The app can suggest one. |
| Modality | XCA (X-ray angiography) or CTA / CT. | Always. | Choose the type of images you will upload. |
| Anatomy | Coronary or aorta, limited to what a model supports. | Always. | The list only offers valid pairs. |
| Intended tasks | What the study is for, for example artery and stenosis research. | Always. | Pick the closest option. |
| Source dataset or release | Where the images came from. | Recommended, for traceability. | Write the dataset name or release. |
| Create research case | Saves the case. | When the form is complete. | Click once. You land on the new case. |
| Find case | Searches and filters the list. | To locate a case. | Type a code or choose a filter. |
| Previous / Next | Moves through pages of the list. | When there are many cases. | Click. |

![A case, Overview & access tab.](guide_images/case_overview.jpg)
*A case, Overview & access tab.*


#### The four tabs inside a case

Each case has four tabs. The arrows at the bottom (Next: Assets, Next: Reviews & notes and so on) walk you through them in order.

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Overview & access | Details, notes, sharing and deletion. | To describe the case or share it. | Click the tab. |
| Assets | The images or volumes that belong to the case. | To see what is uploaded. | Click the tab, click an item to inspect it. |
| Reviews & notes | The doctor's review and decision for this case. | To read or record a review. | Click the tab. |
| Analysis history | Every saved AI run for this case. | To reopen an old result. | Click the tab. |
| Open analysis | Jumps to the analysis page for this case. | To run or view results. | Click it. |
| Reports | Jumps to the report page for this case. | To export. | Click it. |


#### On the Overview & access tab

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Workflow & handoffs | Shows the case stage and who is involved. | To see where the case stands. | Read it. Use the stage buttons your role allows. |
| Note category and Case note, Post note | Adds a de-identified note for the team (General, Image quality, Model finding, Clinical review). | To leave a message. | Pick a category, type the note, click Post note. |
| Patient ID (pseudonym), Age band, Gender, Imaging modality, Source dataset, Source reference, Scan date | Case details. | To keep the record accurate. | Fill only de-identified values. |
| Optional clinical context checkboxes (Hypertension, Diabetes and so on) | Adds permitted clinical factors for research. | Only when your project allows it. | First tick the permission box, then the factors. |
| De-identified clinical notes | Free text without personal details. | For short context. | Type, then save. |
| Save case details | Stores the details. | After editing. | Click it. |
| Export Report | Downloads a summary of the case record. | To keep a copy of the case file. | Click it and wait for the download. |
| Assign access (User email or ID, Access level) | Gives another person access: Read, Review, or Edit and upload. | To share the case. | Type their email, choose a level, click Assign access. |
| Delete case... | Moves the case to Trash (an administrator can restore it). | To remove a case you no longer need. | Click it and confirm. |

![The Assets tab.](guide_images/case_assets.jpg)
*The Assets tab.*


### F3. Data & Uploads

Where files are added to a case. The page adapts: a 2D case shows image upload, a 3D case shows volume upload.

![Uploading and preparing 2D images.](guide_images/uploads_2d.jpg)
*Uploading and preparing 2D images.*


#### 2D image upload

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| What are you uploading? (Case image preparation / Research dataset) | Chooses between one case's images and a dataset of images with annotations. | Use Case image preparation for normal work. | Click the card. |
| Medical images and scanned PDFs (drop area) | Accepts PNG, JPEG, DICOM and scanned PDF. | To add images. | Drag files in or click to browse. PDFs are converted to images. |
| Frame or page selection | Chooses which frame of a DICOM or page of a PDF to use. | For multi-frame files. | Pick the one that shows the vessels. |
| Preprocessing profile (Standard, noise reduction, contrast enhancement, both) | Chooses how the copy is prepared. | Start with Standard. Try an enhancement if the image is dark or noisy. | Select it. Enhancements may change thin vessels and are not proven to improve accuracy. |
| Optional ROI (for example 40,50,300,300) | Crops to a region: x, y, width, height in pixels. | To remove borders or text. | Type four numbers, or leave empty. |
| Validate and upload N files | Checks the files, rejects duplicates and bad formats, then stores the original and a prepared copy. | When your files are chosen. | Click and wait for the three steps: Select, Validate, Quality check. |
| Validate & reprocess saved original | Prepares the already saved original again with new settings. | To try another profile without uploading again. | Change the profile, click it. |
| Open analysis / Reports / Back to case inventory | Navigation shortcuts. | After uploading. | Click. |

![Uploading a 3D CTA volume.](guide_images/uploads_3d.jpg)
*Uploading a 3D CTA volume.*


#### 3D volume upload

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Research volume workflow / Research dataset | Chooses model analysis of one volume or a research dataset. | Use the volume workflow to run the 3D model. | Click the card. |
| Original de-identified coronary CTA volume (Choose File) | Selects a .nii, .nii.gz, ZIP of DICOM, or DICOM files. | To add the CT. | Click Choose File. The app validates ordering, spacing and shape. |
| Confirm the source is Hounsfield-unit CT and research-only (checkboxes) | Records that you uploaded the original scan for research. | Always required. | Tick both boxes. |
| Run 3D segmentation | Uploads, checks the volume and starts the 3D model. | When the file and boxes are ready. | Click and wait. The job goes queued, running, completed. On CPU it can take minutes. |
| Open saved 3D analysis | Opens the finished run. | After completion, or to reopen a saved run. | Click it. |
| Optional 3D preparation (median denoising, local contrast, ROI x,y,z,w,h,d, mask, spacing) | Generic volume preparation and export. It is not model inference. | Only for preparing data. | Open the optional box and fill what you need. |

> **Important.** 3D inference needs the 3D model file from Part C2. If it is missing the page says so and does not pretend to run.


### F4. AI Analysis, 2D (Coronary analysis)

The main workspace for an X-ray angiography study. Doctors see it as Image Review, technicians as Image Inspection, and researchers as Analysis & Explainability. At the top, three selectors choose what you look at.

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Case | Chooses the study. | First. | Pick from the list. |
| Study image | Chooses the image in the case. | When a case has several images. | Pick one. |
| Saved analysis run | Chooses an earlier result to reopen. | To review a past run. | Pick a run (date and short id). |
| Run coronary analysis / Run new analysis | Starts the artery and stenosis models on this image. | When no run exists or after changing preprocessing. | Click and wait. Results are saved as a new run; old runs stay. |

The row of rounded section buttons under the title jumps to each part of the page. They appear as data becomes available.

| Section button | What you will find |
|---|---|
| Overview | Combined findings: artery outline, vessel measurements, possible narrowing (saved candidates), screening result and severity status. |
| Source & preprocessing | Where the image came from and every processing step applied. |
| 2D viewer | The image viewer with layers, zoom and the findings inspector. |
| Stenosis candidates | The suspected narrowings with raw scores and positions. |
| Segmentation | Mask sizes, scores, run time. |
| Vessel analysis | Centerline length, widths and branch counts. |
| Explainable AI | Saved heatmaps for this run. |
| Model evaluation | Model identity, checkpoint hash and limits. |
| Measurements & severity | Diameter workflow and the research severity status. |
| Review & history | All runs of this image. |
| Reports & exports | Save report versions and download them. |

![2D overview: combined findings for a saved run.](guide_images/real_2d_overview.jpg)
*2D overview: combined findings for a saved run.*

![The 2D viewer with the AI overlay.](guide_images/real_2d_viewer.jpg)
*The 2D viewer with the AI overlay.*


#### The 2D viewer layer buttons (left column)

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Localization | Shows boxes around suspected narrowings. | To see where candidates are. | Click it. |
| Original | The image as uploaded. | To judge the raw image. | Click it. |
| Processed | The prepared copy the model saw. | To check preprocessing. | Click it. |
| Artery mask | The predicted artery area in colour. | To check the outline. | Click it. |
| AI overlay | Mask plus candidate boxes on the image. | The best first look. | Click it. Use Overlay opacity to fade it. |
| Centerline graph | The thin line through each vessel with branch points. | To follow vessel paths. | Click it. |
| Vessel contours | Outlines of the vessel edges. | To check widths. | Click it. |
| Artery probability / Stenosis probability | Heat map of model confidence per pixel. | To see how sure the model is. | Click it. Bright means more confident. |
| Feature activation | Where internal model features respond. | For understanding the model. | Click it. |
| Grad-CAM / Grad-CAM++ | Attribution heat maps (explainability). | To see what drove a finding. | Click it. More in F6. |
| Measure | Lets you measure a distance on the image (shown when available). | For rough pixel measurements. | Click it, then click two points. |


#### View controls under the image

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Zoom out / Zoom in | Shrinks or enlarges the image. | To inspect detail. | Click, or use the mouse wheel. |
| Reset view | Returns to the default zoom and position. | When lost. | Click. |
| Fit image to screen (expand icon) | Fits the image to the panel or goes full screen. | For a bigger look. | Click. |
| Pan Left, Right, Up, Down | Moves the zoomed image. | After zooming in. | Click, or drag the image. |
| Compare with (Off or a layer) | Shows a second layer to the right of a draggable divider. | To compare original and overlay. | Choose a layer, drag the divider. |
| Overlay opacity slider | Controls how strong the overlay is. | To see the image beneath. | Drag it. |

![Candidates list with raw scores and a focus box.](guide_images/real_2d_candidates.jpg)
*Candidates list with raw scores and a focus box.*


#### Stenosis candidates and the findings inspector

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Candidate cards (C1, C2, C3) | Each shows a raw model score and box coordinates. | To focus on one suspected region. | Click a card to highlight it on the image. |
| Download candidate locations | Saves the candidate list. | To use them elsewhere. | Click it. |
| Saved path (P1, P2...) | Chooses a vessel path for the width profile. | To read widths along one vessel. | Pick a path. |
| Download run-bound width evidence | Saves the width numbers for this exact run. | For records. | Click it. |
| Reassess saved-run measurement readiness | Re-checks whether measurements meet the quality gates. | After new information. | Click it. |

> **Important.** A candidate is a **model-flagged region**, not a confirmed lesion. Raw score is not a probability of disease. Widths are in image pixels unless calibration is recorded. No candidate does not mean the vessel is normal.


#### Align two images

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Align two images of this case | Matches a second frame to the selected image after a shift, rotation or small scale change. | When you want to compare two frames. | Open the panel, pick the second image, run the alignment. |
| Blend (red reference, green aligned) / Checkerboard | Two ways to check the alignment. | To see if the frames match. | Click either. |


### F5. AI Analysis, 3D (CTA volume analysis)

When the case is a 3D study, the same page becomes the CTA workspace. It has twelve sections in one long page. Use the rounded buttons at the top to jump between them.

![3D overview of a saved run.](guide_images/v3d_overview.jpg)
*3D overview of a saved run.*

| Section | What it shows |
|---|---|
| Overview | Model, source size, segmentation status, number of paths, candidates, estimated narrowing, severity. |
| Source & preprocessing | A checklist proving the volume was validated: source type, geometry, preparation and mask alignment. |
| 3D & MPR viewer | Linked slice views and a 3D surface (F5.1). |
| Segmentation | Predicted components and reviewer corrections (F5.2). |
| Vessel analysis & CPR | Vessel paths and the straightened curved view (F5.3). |
| Stenosis candidates | A list of suspected narrowings along the paths. |
| Measurements | Diameters, areas and cross-sections at the candidate (F5.4). |
| Severity | Research severity text, with expert review required. |
| Model evaluation | Reference mask comparison and published validation numbers. |
| Explainable AI | Volumetric attribution of the vessel segmentation. |
| Review & history | All saved runs and reviewer edits. |
| Reports & exports | Saved report versions and downloads. |

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Upload or prepare a volume | Goes to Data & Uploads to add a volume. | When the case has none. | Click it. |
| Create report | Opens Reports on this exact case and run. | When you want a report. | Click it. |
| Saved analysis run (selector) | Chooses which run to show. | To compare runs. | Pick one. |


#### F5.1 The 3D & MPR viewer

![Linked axial, sagittal and coronal views with the segmentation.](guide_images/v3d_viewer.jpg)
*Linked axial, sagittal and coronal views with the segmentation.*

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Four panels / Single plane | Shows all four views or one large view. | Single plane for detail. | Click one. |
| Preset (Coronary CTA 800/300, Soft tissue, Lung, Bone) | Sets window width and level for the CT contrast. | To make the right tissue visible. Use Coronary CTA for vessels. | Choose a preset, or type W and L yourself. |
| W and L | Window width and level numbers. | For fine tuning. | Type values. |
| Show original CTA / Show segmentation | Hides or shows the mask. | To check the mask against the raw scan. | Click it. |
| Segmentation opacity | How strong the mask colour is. | To see anatomy under it. | Drag the slider. |
| Zoom out / Zoom in all MPR panels, Reset zoom and crosshair | Zoom all slice views together or reset. | For overall inspection. | Click. |
| Zoom out, Zoom in, Fit for Axial, Sagittal or Coronal | Zoom one plane only. | To inspect one view. | Click the icon on that panel. |
| Full screen | Makes the viewer fill the screen. | For presentation. | Click it, press Esc to leave. |
| Crosshair (yellow) | Marks the same point in every view. | To locate a spot. | Click in any view to move it. Slice numbers update. |
| Technical position | Shows the exact position in millimetres. | To record where you are. | Open the box. |
| 3D surface: Angled, Anterior, Lateral, Superior | Preset camera angles for the vessel model. | To look from a side. | Click one. |
| 3D surface: Rotate left/right, Tilt up/down | Turns the 3D model. | To look around it. | Click, or drag the model. |
| Zoom out / in 3D, Fit vessel surface | Resizes the 3D model. | For detail. | Click. |
| 3D surface opacity, Floor grid | Style of the 3D view. | For clarity. | Slider and tick box. |
| Show N disconnected fragments | Includes small separate pieces of the mask. | To see everything the model drew. | Tick it. Large pieces are shown by default. |


#### F5.2 Segmentation: components and reviewer corrections

![Predicted components, with their size and centre.](guide_images/v3d_segmentation.jpg)
*Predicted components, with their size and centre.*

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Show in views | Moves all views to that component. | To inspect one piece. | Click on a row. |
| Exclude | Marks a component as not coronary. | For a wrongly detected piece, for example outside the heart. | Tick it, add a reason, save. |
| Paint crosshair voxel / Erase crosshair voxel / Undo last voxel | Edits the mask one voxel at a time at the crosshair. | For small manual fixes by an authorised reviewer. | Move the crosshair, click the tool. |
| Reason for the correction | Explains the edit. | Always when you save a correction. | Type a short reason. |
| Saved versions, NIfTI, Original model mask | Each saved edit is a new version. You can download it or return to the original model mask. | To keep the history. | Click a version. |

> **Tip.** Edits never overwrite the original model mask. Only doctors, clinicians and administrators with review access can save corrections.


#### F5.3 Vessel analysis and curved reformation (CPR)

![A straightened vessel along one extracted path, with its width profile.](guide_images/v3d_vessel.jpg)
*A straightened vessel along one extracted path, with its width profile.*

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Path (selector) | Chooses which extracted vessel path to straighten. | To study a branch. | Pick a path. |
| View CT without overlay | Hides the mask on the straightened image. | To judge the raw vessel. | Click it. |
| CPR mask overlay opacity | Strength of the mask on the CPR image. | For clarity. | Drag. |
| Rotation about the vessel axis | Turns the view around the vessel. | To check all sides. | Drag the slider. |
| Advanced CPR display controls, Display proportions, Preserve physical proportions, Expand path to panel width | How the image is stretched. | Keep proportions on for true shapes. | Open the box and choose. |
| Distance along path | Position in millimetres along the vessel. | To find where a feature is. | Click on the image or profile. |
| Vessel width profile | Width in millimetres along the path. | To see tapering and narrowing. | Read the chart. A dip may suggest narrowing. |
| Minimum position and Reference position (mm) | Reviewer's own choice of the narrowest point and a healthy reference point. | To record your judgement. | Type values or click on the profile. |
| Decision (Accept as vessel, Uncertain, Reject), Narrowing, Artery, Notes | Saves your review of the path. | To record a decision on a path. | Choose, add notes, save. It is stored as a separate version with your name and time. |
| Clear markers | Removes your markers. | To start over. | Click it. |


#### F5.4 Candidates, measurements and severity

![Perpendicular lumen sections and measurements for one candidate.](guide_images/v3d_measure.jpg)
*Perpendicular lumen sections and measurements for one candidate.*

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Select a geometry candidate | Chooses which suspected narrowing to inspect (Candidate 1 - Path 3 and so on). | To move between candidates. | Pick one. |
| View in MPR + 3D | Moves the crosshair and 3D view to that candidate. | To see it in context. | Click it. |
| Minimum diameter, Reference diameter, Diameter narrowing, Area narrowing | Numbers measured on the predicted mask. | To judge size. | Read them. They are experimental, from the mask only. |
| Quality, areas, sensitivity and technical details | Quality checks and how sensitive the result is to sampling. | To decide whether to trust the numbers. | Open the box. |
| View 2D cross-sections and exact section values | Shows perpendicular slices and their exact values. | For close study. | Open the box. |
| Measurement locations (1 Minimum, 2 Reference proximal, 3 Reference distal) | Markers in 3D. | To see where measurements were taken. | Look at the numbered markers. |

![Research severity text for the 3D result.](guide_images/v3d_severity.jpg)
*Research severity text for the 3D result.*

> **Important.** 3D severity is experimental, based on the predicted mask only, and always says expert review is required. It is not a clinical grade.


#### F5.5 Model evaluation, review and reports for 3D

![Reference mask evaluation and published validation.](guide_images/v3d_eval.jpg)
*Reference mask evaluation and published validation.*

**Case reference mask evaluation** compares the prediction with an expert mask for the same source volume. It shows Dice, IoU, HD95 and ASSD only when a matching reference is attached. Without it the page says the numbers are unavailable. **ImageCAS development validation** and **ASOCA external expert-reference evaluation** show how the model did on those cohorts (they are different data and not comparable).

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Source-grid mask (NIfTI) | Downloads the mask in the original scan geometry. | To use the mask in another tool. | Click it. |
| Probability volume | Downloads the model's probability values. | For research. | Click it. |
| Result JSON | Downloads the full machine-readable result. | For scripts. | Click it. |

![Reports and exports for a saved 3D run.](guide_images/v3d_reports.jpg)
*Reports and exports for a saved 3D run.*


### F6. Severity Review

A queue of cases waiting for or holding a human review. It is where a doctor records their own decision. The AI output is shown for reference, but the decision is stored separately and never mixed with it.

![The review queue.](guide_images/severity_list.jpg)
*The review queue.*

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Search (case, modality, anatomy, reviewer or status) | Filters the queue. | To find a case. | Type, and use the filter menu. |
| Open evidence & assessment | Opens that case's saved analysis with the decision form. | To start or read a review. | Click it on a row. |
| Back to review queue | Returns to the list. | After reviewing. | Click. |
| 1 Image Review, 2 Explainable AI, 3 Severity Review, 4 Reports | A four-step path through the review. | To work in order. | Click each step; steps unlock once a run exists. |

![An opened review.](guide_images/severity_open.jpg)
*An opened review.*

Further down, the **Doctor's decision** form records the decision, the assessed severity, notes and follow-up. Submitting it saves your assessment with your name and the time. It does not change the AI result.


### F7. Explainable AI

![The Explainable AI page.](guide_images/real_xai.jpg)
*The Explainable AI page.*

Explainability shows **where in the image the model was looking** when it made a finding, and then tests whether that map is trustworthy. Heat maps are not proof that a finding is true.

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Overview, Gallery, Checks, Methods, Inventory, Studies, Guide | Jump to parts of the page. | To go straight to what you need. | Click a tab. |
| Top numbers (Saved explanations, Ready to view, Verification run, Checks passed, Need attention) | Summary of all saved explanations. | To judge overall coverage. | Read them. |
| Gallery: Overlay on the image / Heatmap only / Raw attribution map | Changes how each saved explanation image is drawn. | To see it in different ways. | Click one. |
| Gallery cards | A saved explanation with its case, method and result. | To open the exact case and run. | Click a card. |
| Method filter (All, Grad-CAM, Grad-CAM++), check filter, case-code filter | Narrows the list. | To find a record. | Choose or type. |
| Download list (CSV) | Saves the table of explanations. | For records. | Click it. |
| Checks (deletion, insertion, randomization) | Show whether removing or adding the highlighted area changes the output as expected, and whether a random model gives a similar map. | To judge faithfulness. | Read pass, fail or not tested. |

> **Tip.** Making an explanation: open a 2D analysis, choose a layer such as Grad-CAM in the viewer, or open the Explainable AI section of the run. In 3D, use the Explainable AI section of the CTA page.


### F8. Model Evaluation (Model Registry)

![Recorded model results.](guide_images/models.jpg)
*Recorded model results.*

Shows which models are installed, how they were trained and the measured results. Nothing here starts training. Administrators see it as Model Registry; researchers and ML engineers as Model Evaluation.

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Demonstration & verification | Evidence that the application behaves as documented, using clearly labelled known-truth fixtures. | To see what was verified. | Click the tab. |
| Model evaluation | Registry, architecture, model comparison and monitoring. | To see the models. | Click the tab. Administrators also see live monitoring. |
| Training & validation | Training scope, datasets and limits. | To understand how far the evidence goes. | Click the tab. |
| Research evidence | Opens the source of a number. | To trace a result. | Click the button on a card. |

> **Important.** ImageCAS validation and ASOCA external results are different cohorts and grids. Do not compare the two scores. The 2D models were trained on ARCADE only. Independent clinical validation has not been done.


### F9. Reports & Exports

![The Reports hub with the case chooser.](guide_images/reports.jpg)
*The Reports hub with the case chooser.*

Choose a case, then a run, and save an **immutable report version**. A report repeats a saved run exactly and never re-runs the model.

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Case cards (Which case is this report for?) | Each card shows the study type, number of runs and reports. | To pick the case. | Click a card. |
| Left and right arrow buttons (above the case cards, with the case count) | Slide the row of case cards sideways. The row also scrolls with the mouse wheel, trackpad swipe, touch or the keyboard arrow keys. | When you have many cases and the one you want is off-screen. | Click the right arrow to move forward and the left arrow to go back. An arrow is greyed out when you reach that end. The selected case scrolls into view by itself. |
| Saved analysis run (3D) / Study image and Saved run (2D) | Chooses what to report on. | To pick the run. | Select it. |
| Open the full analysis / Back to Image Review | Goes to the analysis page. | To check the result first. | Click it. |
| Preview PDF | Shows the PDF in the page. | To check it before downloading. | Click it. |
| PDF, CSV, JSON, Evidence ZIP | Download the report in that format. The ZIP also holds the images and file hashes. | PDF to read, CSV for spreadsheets, JSON for software, ZIP as full evidence. | Click the format. |
| Generate new version / Save new report version | Creates the next numbered version. | When you want a fresh export. | Click it. Old versions stay. |
| Saved report version (selector) | Chooses which version to download. | To get an older version. | Pick the version. |
| Contents (checkboxes) | Chooses what goes into a 2D report: images, measurements, candidates, review. | To shorten or lengthen the report. | Tick or untick. |

> **Important.** Exports need export permission on the case and in your role. If you see Research export permission required, ask the case owner or an administrator.


### F10. Profile & Settings

![Profile and security.](guide_images/profile.jpg)
*Profile and security.*

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Save profile | Stores your name and email. | After editing. | Click it. |
| Username / Save username | Sets your sign-in name. | To choose a short name. | Type and save. |
| Change password | Sets a new password. | Regularly, or if you suspect a leak. | Type the current and new password, click it. |
| Show password (eye) | Reveals what you typed. | To check typing. | Click. |
| Connect Google / Hospital or University SSO | Links another sign-in method. | When your site has set it up. | Click and follow the steps. |
| Sessions: Show all sessions, Sign out all sessions | Lists where you are signed in and ends them all. | If you lost a device. | Click, then sign in again. |
| Recent activity: Show all activity | A history of your own actions. | To audit your use. | Click. |
| Request workspace access (role, reason) / Submit access request | Asks an administrator for a different role. | When you need more access. | Pick the role, describe the need without patient details, submit. |
| Appearance | Chooses how the interface looks. | For comfort. | Pick an option and it applies at once. |


## Part G. Complete 2D walkthrough (X-ray angiography)

> For the detailed version with when-to-use notes for every section and button, read **Part L**.

1. Sign in and open **Research Cases** (or use the + button).
2. Click **Create case**. Enter a code such as DEMO-2D-001, Modality **X-ray angiography**, Anatomy **coronary**, Intended task **Artery and stenosis research**. Click **Create research case**.
3. Open **Data & Uploads**. Choose **Case image preparation**. Drop in a de-identified angiogram (PNG, JPEG, DICOM or scanned PDF). Keep the profile on **Standard**. Click **Validate and upload**.
4. Wait for the three steps (Select, Validate, Quality check) to turn green. Look at the preview to make sure it is the right image.
5. Click **Open analysis**. Check that Case, Study image and Saved run show your study.
6. Click **Run coronary analysis**. Wait until the run appears. This usually takes under a minute.
7. Read **Combined findings** on the Overview. Note whether the screening result says model-flagged region and how many candidates were saved.
8. Open the **2D viewer**. Click **Original**, then **AI overlay**. Zoom in. Use Compare with to check the overlay against the original.
9. Open **Stenosis candidates**. Click C1, C2 and C3 in turn to see each one on the image. Remember they are suspected regions only.
10. Open **Vessel analysis** and **Measurements & severity**. If no calibration is recorded, widths are in pixels and severity says not assessed. That is correct.
11. Open **Explainable AI**. View Grad-CAM or Grad-CAM++ and read the check results.
12. A doctor opens **Severity Review**, clicks **Open evidence & assessment** and records a decision and notes.
13. Open **Reports & exports**. Click **Save new report version**, then download **PDF**, **CSV**, **JSON** and **Evidence ZIP**.
14. Reload the page. Open **Analysis history** on the case and reopen the saved run. It is the same result.
15. Sign out from the account menu. Open the address again: you are sent back to sign-in.


## Part H. Complete 3D walkthrough (coronary CTA)

> For the detailed version with when-to-use notes for every section and button, read **Part M**. Doctors, clinicians, researchers, technicians and administrators can upload a volume, either in **Data & Uploads** or directly in the case's **Assets** tab.

1. Make sure the 3D model file is installed (Part C2) and the health check shows the 3D model as available.
2. Create a case with Modality **CTA** and Anatomy **coronary** (or aorta).
3. Open **Data & Uploads**. Choose **Research volume workflow**. Choose the NIfTI file, a ZIP of DICOM or the DICOM files. Tick the Hounsfield-unit and research-only boxes. Click **Run 3D segmentation**.
4. Wait while the status goes from queued to running to completed. Click **Open saved 3D analysis**.
5. On **Overview**, read the model name, volume size, number of paths and candidates.
6. On **Source & preprocessing**, check that every line says Checked.
7. In the **3D & MPR viewer**, keep the preset on Coronary CTA. Move the crosshair. Use **Show original CTA** to compare the mask with the raw scan. Try **Single plane**, **Full screen** and the 3D buttons Angled, Anterior, Lateral and Superior.
8. In **Segmentation**, click **Show in views** on a small component. If it is clearly not a coronary vessel, a reviewer can exclude it and give a reason.
9. In **Stenosis candidates**, choose a candidate and click **View in MPR + 3D**.
10. In **Measurements**, read minimum and reference diameter and the narrowing. Open the quality details to see whether the numbers can be trusted.
11. In **Vessel analysis & CPR**, choose a path and read the straightened vessel and the width profile. A reviewer may set minimum and reference positions and choose Accept, Uncertain or Reject. This is saved as a new version.
12. Read **Severity**. It is research-only and says expert review is required.
13. Open **Explainable AI** to create or view the volumetric attribution.
14. Open **Model evaluation**. If a matching expert reference mask exists, attach it to see Dice, IoU and HD95.
15. Click **Create report**. On Reports, **Generate new version**, then **Preview PDF** and download PDF, CSV, JSON and Evidence ZIP.
16. Reopen the case later from Analysis history. The saved run, reviewer edits and reports are all still there.


## Part I. Administration

These sections are for administrators only. Every action here is recorded in the Audit Log.


### I1. User Management

![User Management.](guide_images/admin_users.jpg)
*User Management.*

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Invite a user (email and role) and Create invitation | Creates a single-use invitation valid for 24 hours, tied to one email. | To add a person to your installation. | Type the email, choose a role, click Create invitation, send them the link. |
| Search (name, email, role or status) | Filters accounts. | To find a person. | Type. |
| Role & account management (per user) | Change role, suspend or reactivate an account. | When someone changes job or leaves. | Open the user, choose the new state, confirm. |
| Access requests & approvals | Requests users sent from Profile & Settings. | To grant or decline extra access after checking eligibility. | Open a request and record your decision. |


### I2. Roles & Permissions

![Roles and permissions.](guide_images/admin_roles.jpg)
*Roles and permissions.*

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Operational permission matrix | Shows which role has which operational grant. | To understand current rights. | Read it. |
| User, grant and reason fields, Save audited decision | Gives or removes a separate operational grant (for example clinical approval) with a written reason. | For exceptions beyond the role. | Pick the user and grant, write the reason, click Save audited decision. |


### I3. Case Access

![Case Access and Case Trash.](guide_images/admin_access.jpg)
*Case Access and Case Trash.*

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Workspace & Case Access | Who can open which cases. | To check or fix sharing. | Read the list. |
| Case Trash | Cases that were deleted. They can be restored. | To recover a case by mistake. | Choose the case and restore it. |


### I4. Audit Logs

![The audit log.](guide_images/admin_audit.jpg)
*The audit log.*

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Action or date (filter) | Filters recorded events. | To find who did what. | Type an action name or a date. |
| Show all loaded events | Expands the list beyond the first rows. | To see everything loaded. | Click it. |


### I5. Operations (monitoring and alerts)

![The Operations console.](guide_images/admin_ops.jpg)
*The Operations console.*

| Button | What it does | When to use it | How to use it |
|---|---|---|---|
| Status banner (All clear or alert level) | Summarises health. | First glance. | Read it. |
| Auto-refresh (30 s) and Refresh | Updates the page automatically or on demand. | To watch live. | Tick the box or click Refresh. |
| Readiness, Requests per check, Server errors, Failed analyses | Four key numbers with trend lines. | To spot problems. | Red numbers need attention. |
| Resources: memory and storage gauges | Percent of memory and disk used. | To avoid running out. | Turn red at the warning level. |
| Alert channels, Send a test alert | Shows the in-app bell and webhook, and sends a test message. | After setting up a webhook. | Click Send a test alert, check the bell. |
| Thresholds | The alert limits, changed with OPS_ variables. | To tune alerts. | Open the list. |
| Live API traffic: Busiest, Slowest, Most errors | Per-route request counts and speed since the service started. | To find slow or failing parts. | Click a sort button. |
| Trends: 1 h, 6 h, 24 h | Charts of requests, errors and free storage. | To see change over time. | Choose a range. |
| Event log: level chips, search, Download events (CSV) | Filters the log, searches by message or request id, and exports. | To investigate an incident. | Pick a level, type in the search box, click Download. |


## Part J. Help


### J1. Glossary

| Term | Meaning |
|---|---|
| XCA | X-ray coronary angiography: a 2D moving or still X-ray image of the heart's arteries. |
| CTA | CT angiography: a 3D scan of the arteries. |
| Segmentation / mask | The model's outline of the artery, drawn over the image. |
| Centerline | A thin line running through the middle of each vessel. |
| Stenosis / narrowing | A section of artery that is narrower than it should be. |
| Candidate | A region the model flags as a possible narrowing. Not a confirmed finding. |
| MLD / RVD | Minimum lumen diameter and reference vessel diameter, used to estimate percentage narrowing. |
| MPR | Multiplanar reconstruction: axial, sagittal and coronal slices of a 3D scan. |
| CPR | Curved planar reformation: a vessel straightened into one flat image. |
| Grad-CAM / Grad-CAM++ | Heat maps showing which parts of an image influenced the model. |
| Dice, IoU, HD95, ASSD | Scores for how closely a mask matches an expert mask. Higher Dice and IoU are better; lower HD95 and ASSD are better. |
| Hounsfield unit (HU) | The brightness scale of a CT scan. |
| De-identified | Has had all personal identifying details removed. |
| Immutable report version | A saved report that is never changed. A new export makes a new version. |


### J2. Troubleshooting

| Problem | What to check |
|---|---|
| The page does not open | Run docker compose ps and curl http://127.0.0.1:8000/api/health/ready. Check the port is free. |
| Port 8000 in use | Change COROVISION_PORT in .env, then docker compose up -d. |
| Cannot sign in after a restart | Do not change JWT_SECRET. If you did, sign in again. |
| A section is missing | Your role does not include it. Ask an administrator. |
| 3D analysis unavailable | The 3D model file is missing. Follow Part C2. |
| Run coronary analysis does nothing | Check that the 2D models are installed: the health check should show 2d available. |
| PDF scan rejected | Install Poppler (brew install poppler, or apt install poppler-utils) and check pdftoppm -v. |
| DICOM rejected | Compressed DICOM may need extra decoders. The app shows a clear message rather than guessing. |
| Export is refused | You need export permission on the case and in your role. |
| Google sign-in fails | Check the client ID, secret, origin and redirect URI in Part C4. |
| Old version still shows after an update | Rebuild (docker compose up --build -d) and press Cmd+Shift+R in the browser. |
| Lost the administrator password | See docs/ADMIN_ACCESS.md for the recovery steps. |


### J3. Responsible use

- Use only public or de-identified images. Never type personal details.
- AI output and a doctor's assessment are different records. A mask is not a confirmed lesion; a score is not clinical confidence.
- Widths and areas in pixels are not physical measurements unless calibration is recorded.
- No candidate does not mean normal. The app never reports a normal finding for that reason alone.
- Models were evaluated on research data only. They are not independently validated for clinical use.
- Real patient use or public deployment needs an approved privacy and security process.


### J4. More documentation

| Topic | File |
|---|---|
| Quick start for a clean clone | docs/QUICKSTART.md and docs/FRESH_CLONE_SETUP.md |
| Administrator setup and recovery | docs/ADMIN_ACCESS.md |
| Sign-in, Google and email | docs/AUTH_SETUP.md |
| 2D AI analysis | docs/AI_ANALYSIS.md |
| 3D inference and CTA workspace | docs/3D_INFERENCE.md and docs/3D_CASE_WORKSPACE.md |
| Explainable AI | docs/EXPLAINABLE_AI.md |
| Monitoring and operations | docs/MONITORING_AND_LOGGING.md and docs/OPERATIONS_AND_READINESS.md |
| Shared team workspace | docs/SHARED_CASE_WORKSPACE.md |
| Architecture | docs/ARCHITECTURE.md |


## Part K. Complete control reference (every remaining button, field and panel)

Parts D to J describe the main screens. This part lists the smaller controls that sit inside them, so that nothing on screen is left unexplained. Controls appear only when your role, the case and the saved run allow them. A control that is greyed out or missing is usually a permission or a missing saved result, not a fault. Every table uses the same four columns as before.

### K1. Notification bell (top bar)

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| Bell icon | Opens the notification panel. A badge shows how many are unread. | To see case, review and system messages sent to you. | Click the bell. Click the same bell, or **Close notifications**, to shut it. |
| Notification view (Inbox / Deleted) | Switches between current and deleted messages. | To find a message you removed, or to clear the inbox. | Click the view you want. The Deleted view says "No deleted notifications" when empty. |
| Select All | Selects every notification currently shown. | Before a bulk action. | Tick it, or tick single rows. |
| Selected notification actions: Mark as read | Marks the selected messages as read. | To clear the badge without deleting. | Select rows, then click it. |
| Delete | Moves the selected messages to Deleted. | To tidy the inbox. | Select rows, then click Delete. |
| Restore selected | Moves selected deleted messages back to the inbox. | After deleting by mistake. | Open the Deleted view, select, click Restore selected. |
| Delete all | Moves every message shown in the inbox to Deleted. | To empty the inbox. | Click it. A confirmation appears. **Confirm delete** proceeds; **Keep notifications** cancels. |
| Open case | Jumps to the case the message is about. | To act on the message. | Click it on a row. |
| Close notifications | Closes the panel. | When finished. | Click it. |

If an update fails the panel shows "Notifications could not be updated". Try again, and check your connection if it repeats.

### K2. Model Evaluation: Model workspace views

The Model Evaluation page has three views, chosen by the buttons under the heading (**Model workspace views**).

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| Demonstration & verification | Known-truth demonstrations, the evidence ledger and downloads (see K3). | To see what the software has been shown to do. | Click the button. |
| Model evaluation | The current application registry, saved evaluations, architecture comparison and monitoring. | To see which models are installed and how they scored. | Click the button. |
| Training & validation | Training scope and limits, connected training release, held-out test report, Evaluation Explorer and Experiment Lab. | To understand where each number comes from and what it does not show. | Click the button. |

Panels you will meet on these views, in the order they appear:

| Panel | What it shows | How to read it |
|---|---|---|
| Registered models & deployment | Each task, its dataset, dimension, modality, installation state and checkpoint SHA-256. | The hash is the identity of the file. If it differs from a report's hash the report does not belong to that model. |
| Deployment history | Which checkpoint was active and when. | Use it to confirm what produced an older run. |
| Connected application models and datasets | Models the running server reports as available. | "No connected tasks reported" means the server has no model loaded for that task. |
| Retained model results / Saved selection evidence | Recorded Dice, recall and the selection decisions, for example the rejected attention candidate. | Metrics belong to the stated split only. |
| Architecture scope / Architecture comparison | Which architectures were tried and how they compare on the same task and metric. | Different tasks are never ranked against each other. |
| Pinned release report explorer | The Evaluation Explorer (see K4). | Search, filter and open any recorded report. |
| Instance-aware ARCADE evaluation | Official-style instance metrics for the stenosis detector. | These differ from the binary-mask pixel scores. |
| Prepared-grid voxel-score studies | 3D voxel-level scores on the prepared grid. | Not per-scan confidence. |
| Held-out test report | The protected test result of the stenosis detector. | Read together with its false-positive count. |
| External experiment imports | Results imported from outside runs (see K5). | Imports never change active inference weights. |
| Research evidence limitations / Training scope & limitations | Plain-language limits of the evidence. | Read before quoting any number. |
| Model analytics (Evaluation, Comparison, Monitoring) | Bar and table views of validation Dice, task inventory and live monitoring. The metric menu offers Dice, IoU, precision, recall and F1. The task menu offers All tasks (labelled separately) or one task. | Choose a metric and a task, then read the table below the chart. Missing metrics are blank, not zero. |

### K3. Demonstration & verification (Research Progress)

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| Refresh evidence every 15 seconds | Reloads the evidence automatically. | To watch a change appear. | Tick or untick it. |
| Download evidence | Saves evidence for the selected item. | To keep a record. | Click it on a card. |
| Download JSON manifest | Saves the machine-readable identity of the demonstration set. | To prove which version was shown. | Click it. |
| Download evidence ZIP | Saves the manifest and supporting files together. | To hand the evidence to a reviewer. | Click it. |
| 2D and 3D measurement demonstrations | Tables of Fixture, Expected, Actual and Outcome for known diameters and controlled tubes. | To confirm the measurement code returns the right answer on known input. | Read the Outcome column. These are synthetic, not model predictions. |
| Severity boundary demonstrations | Checks band edges of the research grading. | To see where one band stops and the next starts. | Read the table. |
| Authoritative demonstration ledger | Module, implementation, evidence status, browser verification, report and the scientific limitation. | To see software status separately from scientific validation. | "Browser" stays false until a real browser run is recorded. |
| Measured experiments, Matched development-validation results | Baseline against candidate on the same split. | To see whether a change helped. | Read the Metric, Baseline and Candidate columns. |
| Recorded work | A list of explicitly recorded actions. | To follow what was done. | Read only. It is not a live agent feed. |

### K4. Evaluation Explorer

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| Evaluation workspace sections | Switches between the explorer's sections, including recall by expert grade, frame-level lesion detection and severity measurement. | To look at a different kind of evidence. | Click a section. |
| Search records | Filters by model, task or dataset text. | To find one report. | Type in the box (placeholder "Model, task or dataset"). |
| Task and Architecture menus | Narrow the list to one task or one architecture. | To compare like with like. | Choose a value, or "All tasks" and "All architectures". |
| Sort | Orders by Architecture A to Z or by recorded Dice. | To rank within a view. | Choose a value. Dice order is not a ranking across tasks. |
| Compare (tick boxes) | Marks two reports for comparison. | To see differences between a baseline and a candidate. | Tick two rows. Comparison is blocked unless task, dataset version, split, aggregation and protocol match. |
| Inspect report | Opens a report's details. | To read provenance, operating point, training history and splits. | Click it on a row. |
| Close details | Closes the open report. | To return to the list. | Click it. |
| Previous and Next | Pages through the list. | When there are many records. | Click them. |
| Export filtered report · JSON | Saves the filtered list as JSON. | To share exactly what you filtered. | Click it after filtering. |

Records include the released models, external validation runs, the unconfirmed operating-point candidate and the ten-case 3D Grad-CAM faithfulness re-test. Each is labelled with its status. An "imported report" is not a newly executed evaluation, and no record here is an independent final test or a clinical performance claim.

### K5. Experiment Lab

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| Experiment lab sections | Overview, Training, Comparison, Datasets, Predictions, Errors, Approval and History. | To move through one imported experiment. | Click a section. |
| Search imported experiments | Filters the list of imported experiments. | When several exist. | Type a name. |
| Open experiment | Loads one experiment. | To inspect it. | Click it, or pick it in the menu. |
| Download import schema / Download policy schema | Saves the JSON formats the importer expects. | Before preparing an import. | Click it. |
| Create acceptance policy · JSON | Creates an immutable acceptance policy from a JSON file. | Before importing a candidate. The policy must exist first. | Choose the file. The message "Immutable acceptance policy created" confirms it. |
| Import experiment JSON | Imports a result bundle. | To bring in an external training result. | Choose the file. Existing checkpoints are not changed and training is not started. |
| Training charts | Learning curves with best-checkpoint and early-stop markers. | To see how training progressed. | Read only. No epochs are invented. |
| Comparison (Select candidate, Baseline) | Shows candidate minus baseline for each metric. | To see a difference. | Pick both. It is blocked unless the protocols are identical. |
| Datasets | Class distribution, annotation types, dataset counts and excluded samples with reasons. | To check the data. | Read only. Counts come from the imported manifest. |
| Predictions: Overlay layer, Opacity, Zoom, Failure cases only, Previous sample, Next sample | Reviews stored predictions against the reference. Layers are prediction, reference, probability and difference when supplied. | To judge sample quality. | Choose a layer, drag opacity, step through samples. Tick **Failure cases only** to show errors. Scroll to pan when zoomed. |
| Errors | Confusion matrix and sample-level errors. | To see what went wrong. | Read only. |
| Review notes, Save sample review, Record this sample review | Appends your note and decision to the audit record. | To record a sample review. | Type notes and click save. |
| Approval: Decision notes, Submit for review | Records approval or rejection. | When a policy has been met. | It needs an independent reviewer, a matching predeclared policy, passing thresholds and reviewed samples. Approval never activates a checkpoint. |
| History | Import and review events. | To audit changes. | Read only. Times are import times. |
| Export experiment report | Saves the experiment report. | To share it. | Click it. |

### K6. AI Analysis, 2D: remaining controls

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| 1 Image Review, 2 Explainable AI, 3 Severity Review, 4 Reports | The four stages of the analysis workflow (Analysis review report workflow). | To move between stages without losing your case. | Click a stage. |
| Case, Study image, Saved analysis run | Three menus that choose what you inspect. | Always first. | Pick a case, then an image, then a run. |
| Image layer | Chooses the layer drawn over the image. Options include localization, processed, overlay, centerline, contours, mask and probability, depending on what the run saved. | To inspect one output at a time. | Choose a layer. A layer missing from the list was not saved for this run. |
| Zoom out, Zoom in, Reset view, Fit image to screen | Change the view of the image. A zoom menu offers Fit, 150%, 200% and 300%. | For fine detail. | Click, or choose a zoom value. |
| Split compare, Layer shown right of the divider, Divider position | Shows two layers side by side with a draggable divider. | To compare, for example the image and the mask. | Turn on Split compare, choose the right-hand layer, drag or slide the divider. |
| Overlay opacity | Fades the overlay. | When the overlay hides detail. | Drag the slider. |
| Saved evidence layers | Lists the layers stored with the run. | To see exactly what exists. | Click an entry to show it. |
| Selected evidence record | Chooses one saved evidence record. | To trace a layer to its record. | Pick it in the menu. |
| Selected stenosis candidate / Saved stenosis candidate bounds | Lists candidate boxes with uncalibrated scores. | To pick a candidate to examine. | Click a candidate in the list or on the image. |
| Clear selection | Removes the candidate highlight. | To see the whole image again. | Click it. |
| Measure | Turns the measurement tool on or off. | To measure on the image. | Click it, then follow the prompts. |
| XAI studio overlay opacity, Compare Grad-CAM methods | Fades the explanation overlay, and shows Grad-CAM and Grad-CAM++ together. | In the Explainable AI stage. | Drag the slider, or click the compare button. |
| Analysis history: Earlier run, Later run | Two menus that compare runs of one image and show the difference. | After re-running an analysis. | Pick both runs. |
| Image and preprocessing provenance | Case ID, image ID, source frame, pipeline version and calibration state. | To prove where a result came from. | Read only. |
| Model candidates, not confirmed lesions | A reminder that scores are uncalibrated. | Always. | Read before interpreting. An empty candidate list does not rule out disease. |

Other 2D panels:

| Panel | What it does | When to use it | How to use it |
|---|---|---|---|
| Image explanation & visual evidence (Image explanation panels) | Gallery of saved explanation images. **Retry unavailable images** reloads failed tiles. **Download displayed image** saves the shown image. | To keep or inspect a panel. | Click a tile, then a button. |
| Align two images of this case (Reference image, Alignment, Overlay view) | Aligns another frame to the selected one. Alignment is **Rigid** (shift and rotation) or **Affine** (adds scale). | When two frames of one case need overlaying. | Choose the reference image and the type, then read the overlay. Alignment is an estimate, so check it. |
| Reviewer mask corrections and reference metrics (2D mask review) | **Paint foreground** and **Undo pixel** edit the saved prepared mask. **Correction reason** records why. Each save keeps the original prediction. | To fix a mask in review. | Click pixels, add a reason and save. |
| Compare with a source-grid expert reference | **Binary source-grid PNG** and **Reference author and provenance**, then **Calculate reference metrics**. | When you have an expert mask on the same grid. | Upload the PNG, tick the confirmation, fill provenance and click Calculate. Distances are in source pixels. |
| CADICA source grades | Separate research classification with candidate, source grade, raw score and bounds. | To see CADICA labels. | Read only. Not the same as the clinician categories. |
| Vessel width profile (Saved path, minimum and maximum mask width, Download run-bound width evidence) | Mask width along an ordered path. | To check width change along a vessel. | Pick a path and read the chart. Source-pixel widths are not millimetres. |

### K7. Severity Review: remaining controls

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| Search review cases | Filters the review list by case, modality, anatomy, reviewer or status. | To find a case. | Type in the box. |
| Review state | Filters by Awaiting review, Reviewed, Needs more evidence or All review-authorized cases. | To work through a queue. | Choose a state. |
| Open evidence & assessment | Opens the case's evidence and the assessment form. | To review. | Click it on a row. |
| Evidence run | Chooses which saved run your assessment belongs to. | When a case has several runs. | Pick a run. |
| Review outcome | Reviewed observation only, Accepted for research review, Needs more evidence or follow-up, or Inadequate image or artifact. | To record your decision. | Choose one. |
| Assessed severity | Unspecified, Insufficient evidence, None observed, Mild, Moderate or Severe. | To record your human grade. | Choose one. It is separate from model output. |
| Protocol to review, Record researcher authorization, Deactivate research protocol | Authorises or switches off a research severity protocol. | Before measurement-based categories are shown. | Pick a protocol, tick the authorization and record it. Deactivate removes it. |
| Calibrated measurement form: Candidate, Minimum local diameter (mm), Reference diameter (mm), Measurement frame, Reference segment identity, Measurement protocol identifier, Calibration evidence, Measurement source | Records reviewed millimetre measurements. | When you have calibrated values from a reviewed source. | Fill every field, tick that you reviewed the reference segment, and save. |
| Candidate measurement summary | Minimum lumen against reference, narrowing, geometric path, quality and research band. | To read the result. | Read only. Source-pixel values are not millimetres. |
| Try a synthetic lumen and severity example | Shows how the calculation works with invented diameters. | To learn the method. | Click it. Nothing is saved to a case or report. |

### K8. Explainable AI (case panel)

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| Explanation target | Chooses the candidate or segmentation target. | Before generating. | Pick a target. |
| Method | Grad-CAM or Grad-CAM++. | To choose the attribution method. | Pick one. |
| Limit to the candidate's predicted mask | Keeps attribution inside the candidate mask. | To reduce spill-over. | Tick it. |
| Show candidate box | Draws the candidate box on the heatmap. | To locate the candidate. | Tick it. |
| Generate | Creates a saved explanation. Needs analysis or review access. | When you want a heatmap. | Click it. Wait for "Saved". |
| Deletion and Insertion | Faithfulness checks for this target. | To see whether the heatmap matters to the model. | Read the result. They run automatically. |
| Model randomization | Checks that the heatmap changes when the model weights are scrambled. | To test explanation sanity. | Read the result. |
| Target and provenance | Target, layer, target value, mask IoU, energy inside the mask, and image and heatmap SHA-256. | To trace the evidence. | Read only. |
| Measurement and severity rationale | Shows the saved measurement for this candidate. | To link the heatmap to a measurement. | Read only. The heatmap is not a measurement. |

### K9. AI Analysis, 3D: remaining controls

**Source and preprocessing (Volume intake)**

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| Source volume (.nii / .nii.gz) | Chooses the CT volume. | Always. | Choose a de-identified NIfTI in millimetres (32 million voxels or fewer). |
| Or select a complete DICOM series | Chooses a whole DICOM series instead. | When you have DICOM. | Select every file of one series. |
| I confirm original Hounsfield-unit CT intensities | Confirms the data are not normalised. | Required for analysis. | Tick it. |
| Optional categorical mask (same source geometry) | Adds a label mask. | When you have one. | Choose the file. |
| Optional fixed reference | Enables rigid registration. | To align to another volume. | Choose the reference. Registration is an estimate. |
| Optional ROI x,y,z,width,height,depth (voxels) | Crops to a region. Example: 0,0,0,64,64,32. | To limit the volume. | Type six numbers. |
| Target spacing x,y,z (mm) | Resamples. Blank keeps the original spacing. | To change voxel size. | Example 1,1,1. |
| Optional 3D median denoising, Optional local contrast enhancement | Preparation filters. | Only if needed. | Tick them. Enhancement can change fine vessels. |
| Volume upload progress | Shows the upload. | While uploading. | Wait for completion. |
| Source validation checklist | Shows which checks passed. | Before running. | Read only. |

**Results**

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| 3D analysis history, Saved runs for this case | Table of Run, Date, Status, Model and Duration. **Open analysis viewer** opens one. | To return to a run. | Click Open. |
| Saved analysis run, Open saved 3D analysis | Chooses and opens a saved result. | Always, to view a result. | Pick, then open. |
| Viewer layout: Four panels, Single plane | Four linked panels, or one large plane. | For overview, or for detail. | Click one. |
| Slice direction | Axial, coronal or sagittal. | To change the plane. | Choose one in single plane. |
| Previous slice, Next slice, Slice position | Step through slices. | To scrub. | Click, drag, or use arrow keys (Shift steps ten). Scroll wheel also works over the image. |
| Zoom out, Zoom in, Fit slice, Zoom out or in all MPR panels, Reset zoom and crosshair | Zoom and reset. | For detail. | Click. Double-click the image to centre it. |
| Mask overlay opacity, Attribution overlay opacity | Fade the predicted mask and the explanation. | When one hides the other. | Drag the sliders. |
| Rendering: Window (W), Level (L), presets | CT brightness and contrast. A preset menu offers named windows or Custom. | To see soft tissue or bone. | Choose a preset or type W and L. |
| Slice PNG | Downloads the current slice. | To keep an image. | Click it. |
| 3D surface: View direction, Rotate left or right, Tilt up or down, Zoom in or out, Fit vessel surface | Turn and zoom the vessel model. | To inspect the shape. | Click the arrows, or drag. Double-click resets. **Retry** reloads a failed surface. |
| Predicted vessel mask, 3D surface opacity, Floor grid, Largest connected component, Disconnected fragments | Display options for the surface. | To judge fragments. | Tick or drag. |
| Curved planar reformation (CPR): Path, Rotation about the vessel axis, CPR mask overlay opacity, Display proportions, Preserve physical proportions, Expand path to panel width, CPR PNG | Straightens one path. | To follow a vessel along its length. | Pick a path, rotate, change proportions. Enlarging does not add detail. |
| CPR review: Minimum position (mm), Reference position (mm), Decision (Accept as vessel, Uncertain, Reject), Artery, Notes, Clear markers | Marks and judges a path. | To record your review. | Place markers, choose, add notes, save. Needs review access. |
| Candidate measurements, Candidate cross-section comparison, Measurement marker legend, 3D measurement locations | Measurements at numbered places. Minimum and reference diameter and area, narrowing, and research grade. | To read measurements. | Click a candidate. Values are experimental, not validated. |
| Review selected candidate measurements, Open CPR at selection | Jumps to the measurement or the CPR view. | To inspect a candidate. | Click. |
| Model outputs: Source-grid mask (NIfTI), Unfiltered model mask, Probability volume, Result JSON | Downloads of model files. | To use outputs elsewhere. | Click a file. |
| Segmentation review: Paint crosshair voxel, Erase crosshair voxel, Undo last voxel, Reason, Save, Saved versions | Corrects the mask. | To fix a mask. | Click a slice, paint or erase, add a reason and save. The original is always kept. |
| Model evaluation: Source-aligned reference mask, Reference provenance, Dice, IoU, HD95, ASSD | Scores the run against an expert mask. | When you have a reference on the exact grid. | Upload a binary NIfTI (labels 0 and 1, up to 32 MiB), tick both confirmations, add provenance. |
| Create report, 3D research report exports: Preview PDF, Previous page, Next page, Close preview, Generate new version, Advanced export details | Builds and previews the 3D report. | To produce a report. | Click Create report, then Preview PDF. Generate new version keeps earlier versions. |

### K10. Case pages, workflow and sharing

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| Case details fields (Patient ID pseudonym, Age band, Gender, Imaging modality, Source dataset or release, Source case or study reference, Scan date) | Describe the case without identifiers. | At intake. | Fill only de-identified values. |
| Enable optional de-identified clinical context | Reveals Medical history, Risk factors and De-identified clinical notes. | Only for a permitted research purpose. | Tick it. It does not verify consent. |
| Discard my edits and load the latest details | Resolves an edit conflict. | When another session changed the case. | Click it. |
| Assign case access (User email or ID, Access level: Read, Review, Edit and upload) | Shares a case. | To add a collaborator. | Enter the email, pick a level, assign. |
| Expert review: Decision, Assessed severity, Reviewer, Notes | Records a doctor's review. | In review. | Fill and save. It is not clinical validation. |
| Workflow & handoffs: Case stage, Participating roles | Shows progress and who takes part. | To see what is next. | Read only. |
| Submit reviewed report for approval, Approval notes, Request changes, Report history | Moves a report through approval. | After review. | Add notes and click. |
| Case notes: Note category (General, Image quality, Model finding, Clinical review), Add a de-identified note, Post note | Shared team notes. | To communicate. | Pick a category, type, post. |
| Delete case, Move case to Trash | Soft deletes a case. | To remove a case. | Type the case code to confirm. An administrator can restore it. |
| Next: Assets | Moves to uploading images. | After creating a case. | Click it. |

### K11. Viewer workspace (read-only role)

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| View assigned cases | Opens your shared studies. | First step. | Click it. |
| Search by case reference | Finds a study. | When you have several. | Type the reference. |
| Assigned studies | The list of cases shared with you. | To open one. | Click a case. |
| Case details | Case reference, scan date, image type, area, status and assigned doctor. | To read the record. | Read only. |
| Recorded clinical results | Review status and the doctor's severity. | To read findings. | Read only. They are not a new diagnosis. |
| Review your account details, Check account details | Opens your profile. | If nothing is shared. | Click it. |

### K12. Administration: remaining controls

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| Invite a user (Email address) | Sends an invitation. New accounts join as Viewer. | To add a person. | Type the email and send. |
| Search accounts | Filters accounts by name, email, role or status. | In a long list. | Type. |
| Filter audit events | Searches the loaded audit events by action or date. | To find an event. | Type. It searches only the loaded window. |
| Case Trash, Restore | Lists deleted cases and restores one. | To undo a delete. | Click Restore. |
| Access requests: Requested workspace, Purpose and eligibility, Submit access request | A person asks for a role. | To request access. | Choose Researcher, Doctor, Clinician or ML Engineer, explain, submit. Do not include patient details. |
| Approve verified access, Reject request, Verification performed or rejection reason | An administrator decides. | To act on a request. | Write at least 20 characters, then click. |
| Operational grants: Account, Action, Decision, Grant action, Revoke action, Authorization reason | Gives technicians and administrators separate permissions for analysis and uploads. | To delegate. | Pick an account, action and decision, add a reason without patient identifiers. You cannot authorise your own account. |

**Operations console**

| Control | What it does | When to use it | How to use it |
|---|---|---|---|
| Refresh, Auto-refresh (30 s) | Reloads the data. | To see now. | Click, or tick auto-refresh. |
| Time range | 1, 6 or 24 hours. | To widen or narrow trends. | Choose one. |
| Alerts firing now, Current signals, Readiness, Resources, Storage used, Free storage | Health at a glance. | Daily. | "All clear" means every check passes. |
| Analysis jobs, Failed analyses (recent), Open AI Analysis jobs | Counts of pending, running, completed and failed jobs. | To spot stuck work. | Click the link to open the jobs. |
| Sort routes: Busiest, Slowest, Most errors | Orders the API route table. | To find a slow route. | Choose one. |
| Live API traffic, Requests, Errors, Server errors | Counters since the process started. | To see load. | Read only. They reset on restart. |
| Trends: Show the latest 12 snapshots | Saved snapshots over time. | To see a pattern. | Read only. |
| Search events, Filter by level (all, info, warning, error, critical) | Filters the event log. | To find an error. | Type a message or request ID, or choose a level. |
| Download events (CSV) | Saves the event log. | To share it. | Click it. Entries hold counts, routes and request IDs, never patient data. |
| Alert channels: In-app bell, Webhook, Send a test alert | Where alerts go. A test alert checks the route. | After configuring a webhook. | Click Send a test alert. Every active administrator is notified. |

### K13. Quick answers to "which button do I use?"

| I want to... | Use |
|---|---|
| See what the AI found on a 2D image | AI Analysis, 2D: choose Case, Study image and Saved analysis run. |
| Compare two layers | Split compare. |
| Fix an error in a mask | 2D Paint foreground, or 3D Segmentation review. |
| Know why the AI highlighted a place | Explainable AI: choose target and method, then Generate. |
| Record a doctor's grade | Severity Review: Review outcome and Assessed severity. |
| Measure in millimetres | Calibrated measurement form in Severity Review, or 3D candidate measurements. |
| Get a report | Reports & Exports, or Create report in 3D. |
| Find a model's checksum | Model Evaluation: Registered models & deployment. |
| Find where a score came from | Evaluation Explorer: Inspect report. |
| Share a case | Assign case access. |
| Clear the bell | Select All, then Mark as read. |
| Check the system is healthy | Operations console. |


## Part L. A 2D case from start to finish (X-ray angiography)

Use this part when you have a de-identified coronary X-ray angiogram (a single image or a short run of frames) and want the artery outline, the model-flagged narrowings, the measurements and a report. It is the order of work a team follows. Each step says **who** can do it, **when** to do it, **what you click**, **what you should see** and **what it does not mean**.

> **Example file.** Use `new_2d_RCA_example.png` or `new_2d_LCA_RAO_example.png` from the example folder (public, de-identified, 512 x 512). Do not use real patient images.

### L0. Before you start

| Check | Why | How |
|---|---|---|
| The application is open at http://127.0.0.1:8000 and you are signed in | Nothing works without a session. | Part D1. |
| Your role can upload | The roles that can create cases, upload and run analysis are Administrator, Doctor, Clinician, Medical Researcher and Technician. Viewers and ML engineers cannot. | Look at the sidebar: you should see Research Cases. Data & Uploads is also in the sidebar for these roles. |
| The 2D models are installed | Analysis needs the artery and stenosis models. | The health check at /api/health shows models ready. The Model Evaluation page lists them. |

### L1. Create the case

**When:** once per study. A case is the folder that holds the images, every analysis run, notes, reviews and reports for one study.

**Who:** Administrator, Doctor, Clinician, Researcher, Technician.

1. In the sidebar open **Research Cases** (Case Inventory for administrators, Case Intake for technicians). Click **Create case**, or the **+** button at the top of the sidebar.
2. **New case code:** a short pseudonym such as `2D-RCA-001`. Never a name, date of birth or hospital number.
3. **Modality:** choose **X-ray angiography**. **Anatomy:** coronary. **Intended tasks:** Artery and stenosis research.
4. **Source dataset or release:** optional, for example the dataset name. This helps later when you trace where an image came from.
5. Click **Create research case**.

**You should see:** a green "Update completed - Research case created" banner and the new case at the top of the case list. The case page has six tabs: **Overview & access**, **Assets**, **Reviews & notes**, **Analysis history**, **Open analysis**, **Reports**. The case starts as a **Draft**.

**What it does not mean:** a draft case has no image yet and no result. Creating a case does not start any analysis.

### L2. Upload the image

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

### L3. Run the AI analysis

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

### L4. Walk through every section of the analysis page

The rounded buttons under the page title (**Overview**, **Source & preprocessing**, **2D viewer**, **Stenosis candidates**, **Segmentation**, **Vessel analysis**, **Explainable AI**, **Model evaluation**, **Measurements & severity**, **Review & history**, **Reports & exports**) jump to the sections of one long page. They are links, not separate pages, and they appear as data becomes available.

| Section | When to open it | What it does for you | Things to check |
|---|---|---|---|
| Overview | First, every time. | The five tiles above and a dark strip with Study, Saved run and Calibration. | Calibration says "Not available - widths in source pixels only" unless a reviewed record supplies it. |
| Source & preprocessing | When a result looks wrong. | Shows where the image came from and every preparation step. | Case ID, image ID, source frame, pipeline version. |
| 2D viewer | To judge the result visually. | The image with switchable layers, zoom, compare and the findings inspector. | Start with **Original**, then **AI overlay**. |
| Stenosis candidates | To look at each suspected narrowing. | One card per candidate with a raw score and box position. | Click a card to see it on the image. Overlapping candidates may be the same region. |
| Segmentation | To see the size of the mask. | Mask pixel counts and scores. | A tiny mask means the artery was barely found. |
| Vessel analysis | To see the vessel tree. | Centerline length, widths, branch points, endpoints and the width profile along a chosen path. | Widths are sampled mask widths, not validated lumen diameters. |
| Explainable AI | To ask why the model flagged something. | A Grad-CAM heat map for one real candidate, with faithfulness checks. | Bright areas are not lesion labels (see L6). |
| Model evaluation | To see which model made the run. | Model identity, checkpoint hash and the limits of its evidence. | The hash must match the one in Model Evaluation. |
| Measurements & severity | After you understand the candidates. | The diameter workflow: minimum and reference lumen, narrowing, research band and the reasons a number is withheld. | Read the Evidence column: it tells you why a value is exploratory or not assessable. |
| Review & history | To compare runs or reopen an old one. | Analysis history with **Earlier run** and **Later run** menus and the difference between them. | Use it after re-running with new settings. |
| Reports & exports | At the end. | Saves report versions and downloads them (L7). | |

### L5. The 2D viewer, button by button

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

### L6. Explainable AI for one candidate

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

### L7. Measure, review and report

1. **Measurements & severity.** The app assesses every compatible saved run automatically. A row shows Candidate, Likely segment, Vessel path, Minimum lumen, Reference lumen, Research severity, Narrowing and Evidence. Values tagged **exploratory** or **exploratory - quality gate failed** are rough mask-width estimates and are not reliable. A value shown as Unavailable or Not assessable is the honest answer when the evidence is not good enough.
2. **Calibrated measurement (optional).** If you have reviewed millimetre values from a trusted source, record them in the form: Candidate, Minimum local diameter (mm), Reference diameter (mm), Measurement frame, Reference segment identity, Protocol identifier, Calibration evidence and Source, then tick that you reviewed the reference segment. Save. Only a reviewed record with a passed quality gate is shown as a reviewed measurement.
3. **Research protocol.** **Record researcher authorization** switches on the experimental research grading for researchers and administrators; **Deactivate research protocol** switches it off. It is research only and not clinical.
4. **Severity Review (Doctor, Clinician, Administrator).** Open **Severity Review**, find the case (search or filter by state: Awaiting review, Reviewed, Needs more evidence), click **Open evidence & assessment**, choose the **Evidence run**, a **Review outcome** and an **Assessed severity**, add notes and save. This is the human assessment. The AI never assigns a clinical grade.
5. **Mask corrections (optional).** In **Reviewer mask corrections**, use **Paint foreground** and **Undo pixel**, give a **Correction reason** and save. The original prediction is always kept.
6. **Reviews & notes tab.** Post de-identified notes (General, Image quality, Model finding, Clinical review). Submit the reviewed report for approval; an approver can approve or **Request changes**.
7. **Reports & exports.** Choose the case and run, click **Save new report version**, then download **PDF**, **CSV**, **JSON** and the **Evidence ZIP**. Each version is kept. The ZIP lists every file with a hash so the evidence can be checked.

### L8. Come back later

Open the case, then **Analysis history**. Every run, review and report version is still there. You can also share the case with a colleague: on **Overview & access**, use **Assign case access** (Read, Review, or Edit and upload).

### L9. What the 2D result can and cannot tell you

- It can: show where the model found vessel pixels, list regions the detector scored, give uncalibrated pixel widths and keep a traceable record.
- It cannot: confirm a lesion, give a calibrated narrowing in millimetres without reviewed calibration, replace a doctor, or say a vessel is normal.
- Model evidence: the 2D detector was trained on ARCADE only; the protected test F1 is about 0.40 with many false positives. Never quote a candidate score as a probability.

### L10. 2D problems and what to do

| What you see | Likely cause | What to do |
|---|---|---|
| No Data & Uploads or no upload form | Your role cannot upload (Viewer, ML Engineer) or the case is read-only for you. | Ask the owner or an administrator for edit access. |
| Upload rejected | Wrong type, over 50 MB, duplicate, or corrupt. | Use PNG, JPEG, DICOM or a scanned PDF and try again. |
| "Run coronary analysis" is greyed | No image, or analysis is unavailable on this install. | Upload first; check the models in Model Evaluation. |
| Screening "Not flagged" but a candidate is listed | The candidate scored below 0.25. | Read **How this label is set**. It is working as designed. |
| Vessel path Unavailable | The measurement method could not match the candidate to a single vessel. | Read the Evidence column. Do not trust a number the page marks exploratory. |
| Likely segment says Model not installed | The vessel-segment model is not loaded in this container. | Start with the segments overlay (Part B) if you need it. |

## Part M. A 3D case from start to finish (coronary CT angiography)

Use this part when you have a de-identified coronary CTA scan as a volume (NIfTI, or a DICOM series) and want a vessel segmentation, 3D views, centerline paths, candidate narrowings, measurements and a research report. 3D work is slower and heavier than 2D, so check the file before you upload.

> **Example files.** `new_3d_coronary_CTA_ASOCA_diseased_15.nii.gz` (330 x 330 x 224 voxels, 0.6 x 0.6 x 0.625 mm, 29 MB) or `example_3d_coronary_CTA.nii.gz` (512 x 512 x 321, 63 MB). The 3D page stays honest: results are research estimates, not clinical findings.

### M0. Before you start

| Check | Why | How |
|---|---|---|
| The 3D model is installed | The page says so if it is missing and does not fake a run. | The health check shows 3D ready; Model Evaluation lists "ImageCAS 3D U-Net". The Docker command includes the 3D overlay (Part B). |
| Your role can upload | Administrator, Doctor, Clinician, Medical Researcher and Technician can upload and run 3D. Viewers and ML engineers cannot. | Look for the upload form in the case's Assets tab. |
| The file fits | NIfTI (.nii or .nii.gz), in millimetres, de-identified, at most 32 million voxels and 384 MB. DICOM: a complete single series. | Check the shape. A 512 x 512 x 224 scan is 58.7 million voxels and is too large: resample it first. |
| It is a real CT in Hounsfield units | The model expects original CT numbers, not a normalised or enhanced export. | You will confirm this with a tick box. |

### M1. Create the case

Same as L1, but choose **Modality: CTA** and **Anatomy: coronary** (or aorta for the aorta workflow). The case page and tabs are the same. A CTA case shows "3D volume workflow" in the case list.

### M2. Upload the volume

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

### M3. Open the saved 3D analysis

Open the case's **Open analysis** tab (or **AI Analysis**). Choose the **Saved analysis run**, then **Open saved 3D analysis**. The page is one long CTA workspace with section buttons: **Overview**, **Source & preprocessing**, **3D & MPR viewer**, **Segmentation**, **Vessel analysis & CPR**, **Stenosis candidates**, **Measurements**, **Severity**, **Model evaluation**, **Explainable AI**, **Review & history**, **Reports & exports**.

| Section | When to open it | What it does for you | Things to check |
|---|---|---|---|
| Overview | First. | Model, source size, segmentation status, number of paths, candidates, estimated narrowing and severity text. | A banner marks synthetic test volumes as "not a medical scan". |
| Source & preprocessing | Before trusting anything. | The validation checklist: source type, geometry, preparation and mask alignment. | Every line should say Checked. |
| 3D & MPR viewer | To inspect the result. | Linked slice views plus a 3D vessel surface (M4). | Compare the mask with the raw scan. |
| Segmentation | To clean the mask. | Lists predicted components and lets a reviewer exclude or paint (M5). | Tiny pieces outside the heart are usually not vessels. |
| Vessel analysis & CPR | To follow a vessel. | Centerline paths and the straightened view (M6). | Artery names need reviewer identification. |
| Stenosis candidates | To find narrowings. | A list of candidates along the paths. | A candidate needs enough centerline on both sides and a stable reference. |
| Measurements | To read numbers. | Minimum and reference diameter and area, narrowing and the quality gate (M7). | Open the quality details. |
| Severity | After measurements. | Research severity text. | It always says expert review is required. |
| Model evaluation | If you have an expert mask. | Dice, IoU, HD95 and ASSD against a reference you attach. | Cohort numbers are separate from this scan. |
| Explainable AI | For attribution. | Volumetric Grad-CAM of the vessel segmentation. | See M8. |
| Review & history | To return later. | All runs, reviewer edits and history. | |
| Reports & exports | At the end. | Create report, preview and download (M9). | |

### M4. The 3D & MPR viewer, button by button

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

### M5. Segmentation: clean up the mask (Doctor, Clinician, Administrator with review access)

1. The list shows each predicted **component** with its voxel count and centre.
2. **Show in views** moves the viewers to that component. If it is clearly not a coronary vessel, tick **Exclude**.
3. For a voxel fix, click a slice to place the crosshair, then **Paint crosshair voxel** or **Erase crosshair voxel**. **Undo last voxel** removes the last queued edit.
4. Type a **Reason for the correction** and save. The original model mask is never changed; every save is a new version under **Saved versions**.

Reviewers who lack review access see the data but not the save buttons.

### M6. Vessel analysis and the curved view (CPR)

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

### M7. Candidates, measurements and severity

1. **Stenosis candidates:** pick a candidate, then **View in MPR + 3D** or **Open CPR at selection**. A yellow marker is the crosshair, orange is the selected path.
2. **Measurements:** for each candidate you see minimum diameter, mean reference diameter, diameter narrowing, lumen area, area narrowing and a research grade. Diameter is derived from the section area (2 x the square root of area over pi), not a caliper reading. Open **Quality, areas, sensitivity and technical details** to see whether the numbers can be trusted.
3. **Candidate cross-section comparison** and **3D measurement locations** show the cut at three numbered places along the path on the predicted mask (not the CT).
4. If no path meets the strict rules (enough centerline on both sides, a stable reference, and at least 25 percent narrowing on perpendicular cross-sections), the page says so and lists only **exploratory path estimates**.
5. **Severity:** research text only. Never a clinical grade. "Awaiting an eligible measurement assessment" is a valid answer.

### M8. Explainable AI and evidence

- **Explainable AI** makes a 3D Grad-CAM of the vessel segmentation. In the recorded ten-case ImageCAS re-test the deletion and insertion checks passed for Grad-CAM and Grad-CAM++ on all ten cases. The 3D randomisation check has not been run, and ASOCA results were mixed. Treat it as supporting evidence only.
- **Model evaluation:** to score this scan, attach a **Source-aligned reference mask** (binary NIfTI, labels 0 and 1, same shape, affine and millimetre units, up to 32 MiB), fill **Reference provenance**, tick both confirmations and save. You then get Dice, IoU, HD95 and ASSD for this scan.

### M9. Report and come back

1. Click **Create report** (or open Reports & Exports on this run).
2. **Generate new version**, then **Preview PDF** (use Previous page, Next page and Close preview).
3. Download **PDF**, **CSV**, **JSON** and the **Evidence ZIP**. **Advanced export details** shows the file hashes.
4. Later, open the case, **Analysis history** or **Saved runs for this case** and **Open analysis viewer**. The run, reviewer edits and report versions are still there.

### M10. What the 3D result can and cannot tell you

- It can: outline vessel-like structures, show them in three views and in 3D, extract centerlines, measure mask-based diameters and areas, and keep a traceable record.
- It cannot: confirm stenosis, replace an expert, identify artery names by itself, or give a validated severity.
- Model evidence: ImageCAS validation Dice is about 0.79 on a 128-voxel prepared grid. The external ASOCA Dice is about 0.36 with HD95 about 21.5 mm, a different cohort and grid, so the two numbers must not be compared.

### M11. 3D problems and what to do

| What you see | Likely cause | What to do |
|---|---|---|
| Upload form missing | Your role cannot upload, or you have read-only access. | Ask the owner for edit access. |
| "Volume analysis is unavailable" | The 3D model file is not installed or the 3D overlay was not used. | Install the model and start with the 3D compose overlay. |
| Upload rejected | Over 384 MB, over 32 million voxels, not in millimetres, or an incomplete DICOM series. | Resample or crop, or select the whole series. |
| Empty vessel mask on a real scan | The scan may not be a coronary CTA, or the field of view misses the heart. | Check the original scan and the Source checklist. |
| A "synthetic geometry test" banner | The run used a generated test volume. | Upload a real de-identified CTA. |
| Slow run | CPU only. | Wait; the run is saved and can be reopened. |

## Part N. Who can do what (summary)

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
