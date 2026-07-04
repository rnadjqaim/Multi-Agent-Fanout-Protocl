# Deploy MAFP UI with GitHub + Render

## Recommendation

Use a **private GitHub repository** first. This project contains patent-related material, so do not make it public before filing or getting legal advice.

## Files Added for Hosting

- `requirements.txt`
- `render.yaml`

Render can use these to install the package and run:

```bash
python -m polycall_agent_protocol.ui_server --host 0.0.0.0 --port $PORT
```

## Step 1: Create a Private GitHub Repo

1. Go to GitHub.
2. Click **New repository**.
3. Name it:

```text
multi-agent-fan-out
```

4. Choose **Private**.
5. Do not initialize with README, license, or `.gitignore` because the repo already has files.

## Step 2: Push from Your Machine

From this folder:

```bash
cd "/Users/r.jqaim/Documents/New project/multi-agent-fan-out"
git add .
git commit -m "Initial MAFP protocol UI and research simulator"
git remote add origin https://github.com/YOUR_USERNAME/multi-agent-fan-out.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username.

## Step 3: Deploy on Render

1. Go to Render.
2. Create **New Web Service**.
3. Connect your GitHub account.
4. Select the private `multi-agent-fan-out` repository.
5. Render should detect `render.yaml`.
6. Use the free plan.
7. Deploy.

Render will give you a public HTTPS URL.

## Important Patent Safety

If you share the Render URL publicly, that may count as public disclosure. For patent safety:

- keep GitHub repo private;
- share the Render URL only with trusted people;
- do not publish the paper yet;
- consider removing `/patent` materials before creating any public version;
- ask a patent attorney before public launch.

## Public Demo Option Later

After filing, create a cleaned public demo repo with only:

- protocol engine;
- UI;
- non-confidential example data;
- no patent drafts;
- no unpublished paper details.
