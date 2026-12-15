# Trust boundary

Use a disposable, loopback-only sandbox with synthetic inputs. Trust the local developer, host, packages, reviewed policy files, database and gateway. Treat issue text, model output and external content as untrusted. The model receives neither the admin token nor a generic execution capability. Optional remote inference sends input to the configured provider.

The token grants all console privileges. There is no multi-user identity, production authentication, process sandbox for arbitrary agent code, rate limiting or tamper-proof storage. The mock and gateway share a process. Control of the process or database could permit rewriting hashes or changing approvals. SHA-256 is not a signature. Short inputs can be guessed from hashes.

The gateway constrains permitted effects. It cannot prove classification correctness, prevent in-scope mistakes or control tools called outside it. Availability failures and invalid HTTP envelopes can abort a workflow before persistence. Monitoring polls committed runs. Queries assume a small local dataset. Before production use, isolate tools and identity, enforce resource-level grants, add durable independent audit storage and review provider and dependency risks.
