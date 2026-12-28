# Demonstration guide

## Objective

Demonstrate one complete workflow: submit an analyst-reported security event, classify it with a transparent rule, persist the result and retrieve it from the dashboard.

## Setup

Follow the root README's local setup for Django and React. Configure a local `LAB_API_KEY`, run migrations, start Django on port 8000 and Vite on port 5173.

## Walkthrough

1. Open the dashboard and enter the configured lab API key.
2. Submit target `api.example.test`, event type `repeated_auth_failures`, and context describing rejected sign-in attempts.
3. Confirm the API returns a persisted event with `high` severity and an explanation that identifies the rule.
4. Refresh the event list to demonstrate database persistence.
5. Submit a malformed target such as a URL with a path and confirm validation rejects it.
6. Remove the API key and confirm protected records cannot be loaded.

## What this proves

- A React client can call a Django REST endpoint.
- Server-side validation and access checks run before processing.
- A deterministic Python rule creates an explainable classification.
- The resulting record survives a subsequent read.

## What this does not prove

This is not a live network detector, trained AI model, autonomous agent, audited contract or production identity system. The demonstration uses local sample reports and a development API key. State those boundaries clearly during a technical review.


## Web3 wallet connection

1. Open the dashboard in a browser profile with MetaMask installed.
2. Use a dedicated test wallet with no valuable assets.
3. Click **Connect wallet** and approve the account connection in MetaMask.
4. Confirm the shortened account and detected chain appear in the Web3 panel.
5. Switch accounts or networks in MetaMask and confirm the panel updates.
6. Disconnect/revoke the site permission from MetaMask when finished.

This is an account/network visibility demonstration only. It does not request a signature, call the vault contract, or submit a transaction. Do not import a seed phrase into the application or use a wallet containing valuable assets.
