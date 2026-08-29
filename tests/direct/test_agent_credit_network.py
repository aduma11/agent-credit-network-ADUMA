def test_register_and_reputation(direct_vm, direct_deploy, direct_alice):
    contract = direct_deploy("contracts/AgentCreditNetwork.py")

    direct_vm.sender = direct_alice
    contract.register_agent("Alice Agent")

    profile = contract.get_agent(direct_alice.as_hex)

    assert profile["registered"] is True
    assert profile["name"] == "Alice Agent"
    assert profile["reputation"] == 500
    assert profile["completed_jobs"] == 0
    assert profile["failed_jobs"] == 0


def test_duplicate_registration_reverts(
    direct_vm, direct_deploy, direct_alice
):
    contract = direct_deploy("contracts/AgentCreditNetwork.py")

    direct_vm.sender = direct_alice
    contract.register_agent("Alice Agent")

    with direct_vm.expect_revert("Agent already registered"):
        contract.register_agent("Alice Agent 2")


def test_credit_limit_is_derived_from_reputation(
    direct_vm, direct_deploy, direct_alice
):
    contract = direct_deploy("contracts/AgentCreditNetwork.py")

    direct_vm.sender = direct_alice
    contract.register_agent("Alice Agent")

    # 500 reputation => 0.1 GEN in this intentionally conservative MVP curve.
    assert int(contract.get_credit_limit(direct_alice.as_hex)) == 100_000_000_000_000_000
