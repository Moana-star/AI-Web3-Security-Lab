const { ethers } = require("hardhat");

async function main() {
  const address = process.env.OWNER_VAULT_ADDRESS;
  if (!address || !ethers.isAddress(address)) {
    throw new Error("Set OWNER_VAULT_ADDRESS to a deployed local contract address.");
  }
  const vault = await ethers.getContractAt("OwnerVault", address);
  const owner = await vault.owner();
  const balance = await ethers.provider.getBalance(address);
  console.log(JSON.stringify({ address, owner, balanceWei: balance.toString() }, null, 2));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
