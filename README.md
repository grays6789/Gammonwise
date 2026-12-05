# Gammonwise for iPhone

This folder turns the Gammonwise web app into an App Store app. GitHub builds it on a Mac in the cloud, so you don't need a Mac.

```
app/Gammonwise.html        the app (the same file as the Claude artifact)
assets/                    app icon and launch screens
pages/                     privacy policy and support pages for the website
scripts/build-web.mjs      makes www/ (inside the iPhone app) and site/ (the website)
scripts/configure-ios.sh   app name, portrait only, iPhone only, export-compliance flag
.github/workflows/
  ios-testflight.yml       builds the app and uploads it to App Store Connect
  pages.yml                publishes the website (landing page, privacy, support) on GitHub Pages; the app itself is not on the web
store/LISTING.md           everything to paste into App Store Connect
store/screenshots/         five 6.9-inch iPhone screenshots
```

## What is already done

- The app works offline in the iPhone build. Fonts are bundled during the build, and it contacts no server, so the privacy label is "Data Not Collected".
- It uses native haptics, saves progress on the phone, has daily reminder notifications, and matches the status bar and launch screen to the app's colours.
- The app icon and launch screen use the logo from inside the app. A loading screen shows while the app starts.
- The privacy policy and support pages are written. The app's links to them are filled in automatically with your GitHub Pages address.
- The App Store listing text, keywords, privacy answers, age-rating guidance and reviewer notes are in `store/LISTING.md`.
- Five screenshots at the required size are in `store/screenshots/`.

## What you need to do

### 1. Join the Apple Developer Program (about 1–2 days)
Go to developer.apple.com/programs/enroll and enroll as an individual. It costs $99 a year. Your legal name appears as the seller. Wait for the approval email.

### 2. Put this folder on GitHub (15 minutes)
1. Create a GitHub account if you don't have one, then create a new repository named `gammonwise`.
   - **Public** repository: GitHub Pages and the Mac build minutes are free.
   - **Private** repository: GitHub Pages needs a paid GitHub plan, and Mac build minutes come out of a small free allowance (roughly 10–15 builds a month).
2. Upload everything in this folder, including the hidden `.github` folder. GitHub Desktop (desktop.github.com) is the easiest way: add this folder as a repository, then publish it. The website's upload button can skip folders whose names start with a dot.

### 3. Turn on the website (5 minutes)
1. In the repository, go to Settings → Pages → Build and deployment → Source and choose **GitHub Actions**.
2. Optional: under Settings → Secrets and variables → Actions → **Variables**, add `SUPPORT_EMAIL` with the email address you want shown on the support page.
3. Go to Actions → "Website (GitHub Pages)" → Run workflow. When it finishes, check that these open:
   - `https://YOUR-USERNAME.github.io/gammonwise/` (the app in a browser)
   - `.../privacy.html`
   - `.../support.html`

### 4. Register the app with Apple (10 minutes)
1. Go to developer.apple.com → Certificates, IDs & Profiles → Identifiers → **+** → App IDs → App.
   - Bundle ID: **Explicit**, `com.gammonwise.app`.
   - If Apple says the ID is taken, use another one, such as `com.yourname.gammonwise`. Then change `appId` in `capacitor.config.json` to match.
2. Go to App Store Connect → Apps → **+** → New App.
   - Platform: iOS. Name: Gammonwise. Language: English (U.S.).
   - Bundle ID: the one from the previous step. SKU: `gammonwise`.

### 5. Give GitHub permission to upload builds (10 minutes)
1. Go to App Store Connect → Users and Access → Integrations → App Store Connect API → Team Keys → **+**.
   - Name it "GitHub" and give it the **Admin** role, which lets the build create its own signing certificate.
   - Download the `.p8` file. You can only download it once, so keep it somewhere safe.
   - Note the **Key ID** and the **Issuer ID** shown on that page.
2. Find your **Team ID**: developer.apple.com → Account → Membership details.
3. In GitHub, go to Settings → Secrets and variables → Actions → **Secrets** and add four secrets:
   - `APPLE_TEAM_ID`: your Team ID
   - `ASC_KEY_ID`: the Key ID
   - `ASC_ISSUER_ID`: the Issuer ID
   - `ASC_KEY_P8`: open the .p8 file in a text editor and paste all of it, including the BEGIN and END lines

### 6. Build and test (30 minutes)
1. Go to Actions → "iOS → TestFlight" → Run workflow, with version `1.0`. The build takes about 10–20 minutes.
2. When the build finishes, open App Store Connect → your app → TestFlight. The build shows "Processing" for a few minutes.
3. Add yourself under Internal Testing. Install the TestFlight app on your iPhone and open Gammonwise from there.
4. Test these: play a full game, open a lesson, do a drill, turn on the reminder, quit the app and reopen it, and check that your progress is still there.

If a build fails, open the failed step, copy the red error text, and bring it back to Claude. A first build often needs one small fix.

### 7. Submit (30 minutes, then Apple's review)
Open your app's 1.0 version page in App Store Connect and fill it in from `store/LISTING.md`:
- description, keywords and URLs
- the screenshots
- the privacy answers
- the age rating
- the price
- the reviewer notes

Choose the TestFlight build, then click **Add for Review**. Review usually takes 1–2 days.

## Updating the app later

1. Ask Claude to change the Gammonwise artifact, then get the updated HTML file.
2. Replace `app/Gammonwise.html` with it and push to GitHub. The website updates by itself.
3. Run "iOS → TestFlight" with a higher version, such as `1.1`. Build numbers go up automatically.
4. Submit the new version in App Store Connect.

## If you have a Mac instead

```
npm install
npm run build
npx cap add ios
npm run ios:assets
./scripts/configure-ios.sh
npx cap sync ios
npx cap open ios
```
In Xcode:
1. Select your team under Signing & Capabilities.
2. Choose Product → Archive, then Distribute App → App Store Connect.

You need Xcode 26 or later.

## A realistic note on the business side

There are already established backgammon apps with strong engines and large player bases. Gammonwise stands out by being free, offline and private, and by combining coaching, lessons and rated bots in one place. Launch it free and watch your downloads, ratings and how many people come back after a week before you add a paid "Pro" tier. A paid tier needs in-app purchases built with StoreKit, Apple takes 15% under its Small Business Program, and it is only worth building if people already use the app regularly.
