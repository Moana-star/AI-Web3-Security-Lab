import React, { useMemo, useState } from "react";
import { ethers } from "ethers";
import { LoaderCircle, WalletCards, RefreshCw, XCircle, CheckCircle2 } from "lucide-react";

declare global {
  interface Window {
    ethereum?: ethers.Eip1193Provider;
  }
}

const ABI = [
  "function owner() view returns (address)",
  "function deposit() payable",
  "event Deposit(address indexed sender, uint256 amount)"
];

export default function OwnerVaultPanel() {
  const address = import.meta.env.VITE_OWNER_VAULT_ADDRESS as string | undefined;
  const [account, setAccount] = useState("");
  const [owner, setOwner] = useState("");
  const [balance, setBalance] = useState("0");
  const [amount, setAmount] = useState("0.01");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const configured = useMemo(() => Boolean(address && ethers.isAddress(address)), [address]);

  async function connectAndRead() {
    setError(""); setNotice("");
    if (!window.ethereum) { setError("Open this page in a browser with an EIP-1193 wallet."); return; }
    if (!configured) { setError("Set VITE_OWNER_VAULT_ADDRESS to the address deployed on your local Hardhat node."); return; }
    setBusy(true);
    try {
      const provider = new ethers.BrowserProvider(window.ethereum);
      const network = await provider.getNetwork();
      if (network.chainId !== 31337n) throw new Error("Switch the wallet to the local Hardhat network (chain ID 31337).");
      const accounts = await provider.send("eth_requestAccounts", []);
      const signer = await provider.getSigner();
      const contract = new ethers.Contract(address!, ABI, provider);
      const [contractOwner, contractBalance] = await Promise.all([contract.owner(), provider.getBalance(address!)]);
      setAccount(accounts[0] || "");
      setOwner(contractOwner);
      setBalance(ethers.formatEther(contractBalance));
      setNotice("Connected to the local contract. No external network was contacted.");
      void signer;
    } catch (e) { setError(e instanceof Error ? e.message : "Could not connect to the local contract."); }
    finally { setBusy(false); }
  }

  async function deposit() {
    setError(""); setNotice("");
    if (!window.ethereum || !configured) { setError("Connect a wallet and configure the local contract address first."); return; }
    setBusy(true);
    try {
      const provider = new ethers.BrowserProvider(window.ethereum);
      const network = await provider.getNetwork();
      if (network.chainId !== 31337n) throw new Error("Deposits are enabled only on local Hardhat chain 31337.");
      const signer = await provider.getSigner();
      const contract = new ethers.Contract(address!, ABI, signer);
      const tx = await contract.deposit({ value: ethers.parseEther(amount) });
      setNotice("Local deposit submitted. Waiting for confirmation…");
      await tx.wait();
      const currentBalance = await provider.getBalance(address!);
      setBalance(ethers.formatEther(currentBalance));
      setAccount(await signer.getAddress());
      setNotice("Local Hardhat deposit confirmed. These are disposable test-chain funds.");
    } catch (e) { setError(e instanceof Error ? e.message : "Local deposit failed."); }
    finally { setBusy(false); }
  }

  return <div className="roadmap-card">
    <div className="roadmap-icon"><WalletCards size={18}/></div>
    <span className="soon">LOCAL CONTRACT · HARDHAT ONLY</span>
    <h3>OwnerVault interaction</h3>
    <p>Read the deployed contract owner and balance, or make a small deposit on the disposable local chain. Mainnet is explicitly rejected.</p>
    <div className="wallet-details">
      <div><small>CONNECTED ACCOUNT</small><b>{account ? account.slice(0,6)+"…"+account.slice(-4) : "Not connected"}</b></div>
      <div><small>CONTRACT OWNER</small><b>{owner ? owner.slice(0,6)+"…"+owner.slice(-4) : "Not loaded"}</b></div>
      <div><small>LOCAL VAULT BALANCE</small><b>{balance} ETH</b></div>
    </div>
    <label>LOCAL TEST DEPOSIT (ETH)<input aria-label="Local test deposit amount" value={amount} onChange={e=>setAmount(e.target.value)} inputMode="decimal"/></label>
    <div className="connection-controls">
      <button className="button secondary" type="button" onClick={()=>void connectAndRead()} disabled={busy}>{busy?<LoaderCircle size={15} className="spin"/>:<RefreshCw size={15}/>} Connect / read</button>
      <button className="button primary" type="button" onClick={()=>void deposit()} disabled={busy||!configured}>Deposit local test ETH</button>
    </div>
    {error&&<div className="feedback error"><XCircle size={14}/>{error}</div>}
    {notice&&<div className="feedback success"><CheckCircle2 size={14}/>{notice}</div>}
    <p className="form-footnote">Requires local Hardhat node + MetaMask configured for http://127.0.0.1:8545. Never use a funded wallet.</p>
  </div>;
}
