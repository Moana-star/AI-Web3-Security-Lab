const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("OwnerVault", function () {
  async function deployVault() {
    const [owner, other, recipient] = await ethers.getSigners();
    const Vault = await ethers.getContractFactory("OwnerVault");
    const vault = await Vault.deploy(owner.address);
    return { vault, owner, other, recipient };
  }

  it("accepts deposits and emits an event", async function () {
    const { vault, other } = await deployVault();
    await expect(vault.connect(other).deposit({ value: ethers.parseEther("1") }))
      .to.emit(vault, "Deposit")
      .withArgs(other.address, ethers.parseEther("1"));
    expect(await ethers.provider.getBalance(await vault.getAddress()))
      .to.equal(ethers.parseEther("1"));
  });

  it("prevents a non-owner from withdrawing", async function () {
    const { vault, owner, other, recipient } = await deployVault();
    await owner.sendTransaction({ to: await vault.getAddress(), value: ethers.parseEther("1") });
    await expect(vault.connect(other).withdraw(recipient.address, ethers.parseEther("1"))).to.be.reverted;
  });

  it("allows the owner to withdraw to a valid recipient", async function () {
    const { vault, owner, recipient } = await deployVault();
    await owner.sendTransaction({ to: await vault.getAddress(), value: ethers.parseEther("1") });
    await expect(vault.withdraw(recipient.address, ethers.parseEther("0.4")))
      .to.emit(vault, "Withdrawal")
      .withArgs(recipient.address, ethers.parseEther("0.4"));
  });

  it("rejects the zero address", async function () {
    const { vault, owner } = await deployVault();
    await owner.sendTransaction({ to: await vault.getAddress(), value: ethers.parseEther("1") });
    await expect(vault.withdraw(ethers.ZeroAddress, ethers.parseEther("0.1")))
      .to.be.revertedWith("Invalid recipient");
  });
});
