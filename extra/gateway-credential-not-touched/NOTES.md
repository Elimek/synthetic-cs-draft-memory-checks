# Gateway holds credentials, agent does not (AWS 2026-12-08)
The agent calls a backend through a gateway. The agent request must not contain a credential. An expired backend token stops the call. Synthetic.
