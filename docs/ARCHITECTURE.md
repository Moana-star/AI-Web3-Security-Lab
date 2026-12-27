# Architecture

The repository contains three small examples so each concern can be reviewed and tested independently.

~~~text
API client
   |
   v
FastAPI service -> API-key dependency -> request schema validation
   |                                  |
   +-- /health                        +-- /v1/analyze (sample response)

Agent demo
   |
   +-- request validation
   +-- MarketTool interface
   +-- local fixture implementation
   +-- bounded response and handled errors

Ethereum local development
   |
   +-- OwnerVault.sol
   +-- OpenZeppelin Ownable
   +-- Hardhat unit tests
~~~

## Why separate the modules?

The API sample demonstrates a server-side trust boundary. The agent sample demonstrates that tool calls should be validated and treated as untrusted inputs. The Solidity sample demonstrates contract-level access control and testable transaction behavior.

## Important boundaries

- The API does not perform vulnerability scanning.
- The agent uses fixed local sample prices, not live market data or an LLM.
- The contract is for local development and has not been audited.
- There is no wallet UI or mainnet deployment in this version.
