const { ethers } = require("hardhat");

async function main() {
  const [deployer] = await ethers.getSigners();
  const Factory = await ethers.getContractFactory("OwnerVault");
  const vault = await Factory.deploy(deployer.address);
  await vault.waitForDeployment();
  const address = await vault.getAddress();
  console.log(JSON.stringify({
    network: (await ethers.provider.getNetwork()).name,
    chainId: (await ethers.provider.getNetwork()).chainId.toString(),
    deployer: deployer.address,
    contract: address
  }, null, 2));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
