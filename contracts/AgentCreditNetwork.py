# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from genlayer import *
from dataclasses import dataclass


@allow_storage
@dataclass
class Agent:
    name: str
    reputation: u256
    completed_jobs: u256
    failed_jobs: u256


@allow_storage
@dataclass
class Job:
    buyer: Address
    worker: Address
    task: str
    evidence_url: str
    amount: u256
    status: str
    decision: str
    reasoning: str


class AgentCreditNetwork(gl.Contract):
    agents: TreeMap[Address, Agent]
    jobs: TreeMap[str, Job]

    INITIAL_REPUTATION: u256 = u256(500)
    SUCCESS_REWARD: u256 = u256(10)
    FAILURE_PENALTY: u256 = u256(30)

    def __init__(self):
        pass

    # ------------------------------------------------------------------
    # Agent identity
    # ------------------------------------------------------------------

    @gl.public.write
    def register_agent(self, name: str) -> None:
        if len(name) == 0 or len(name) > 64:
            raise gl.vm.UserError("Invalid agent name")

        sender = gl.message.sender_address
        if sender in self.agents:
            raise gl.vm.UserError("Agent already registered")

        self.agents[sender] = Agent(
            name=name,
            reputation=self.INITIAL_REPUTATION,
            completed_jobs=u256(0),
            failed_jobs=u256(0),
        )

    @gl.public.view
    def get_agent(self, account: str) -> dict:
        agent = self.agents.get(Address(account))
        if agent is None:
            return {
                "registered": False,
                "name": "",
                "reputation": 0,
                "completed_jobs": 0,
                "failed_jobs": 0,
            }

        return {
            "registered": True,
            "name": agent.name,
            "reputation": int(agent.reputation),
            "completed_jobs": int(agent.completed_jobs),
            "failed_jobs": int(agent.failed_jobs),
        }

    @gl.public.view
    def get_reputation(self, account: str) -> u256:
        agent = self.agents.get(Address(account))
        if agent is None:
            return u256(0)
        return agent.reputation

    @gl.public.view
    def get_credit_limit(self, account: str) -> u256:
        agent = self.agents.get(Address(account))
        if agent is None:
            return u256(0)

        # Simple MVP credit curve:
        # 500 reputation => 1 GEN
        # 1000 reputation => 5 GEN
        # capped at 25 GEN
        score = int(agent.reputation)
        if score < 500:
            return u256(0)

        limit = (score - 400) * 10**15
        cap = 25 * 10**18
        if limit > cap:
            limit = cap
        return u256(limit)

    # ------------------------------------------------------------------
    # Escrow
    # ------------------------------------------------------------------

    @gl.public.write.payable
    def create_job(
        self,
        job_id: str,
        worker: str,
        task: str,
        evidence_url: str,
    ) -> None:
        if len(job_id) == 0 or len(job_id) > 96:
            raise gl.vm.UserError("Invalid job id")

        if job_id in self.jobs:
            raise gl.vm.UserError("Job already exists")

        if gl.message.value == u256(0):
            raise gl.vm.UserError("Send GEN as escrow")

        worker_address = Address(worker)

        if worker_address == gl.message.sender_address:
            raise gl.vm.UserError("Buyer and worker must differ")

        if self.agents.get(worker_address) is None:
            raise gl.vm.UserError("Worker is not registered")

        self.jobs[job_id] = Job(
            buyer=gl.message.sender_address,
            worker=worker_address,
            task=task,
            evidence_url=evidence_url,
            amount=gl.message.value,
            status="OPEN",
            decision="UNRESOLVED",
            reasoning="",
        )

    @gl.public.write
    def submit_evidence(self, job_id: str, evidence_url: str) -> None:
        job = self.jobs.get(job_id)
        if job is None:
            raise gl.vm.UserError("Job not found")

        if gl.message.sender_address != job.worker:
            raise gl.vm.UserError("Only the worker can submit evidence")

        if job.status != "OPEN":
            raise gl.vm.UserError("Job is not open")

        job.evidence_url = evidence_url

    @gl.public.view
    def get_job(self, job_id: str) -> dict:
        job = self.jobs.get(job_id)
        if job is None:
            return {"exists": False}

        return {
            "exists": True,
            "buyer": job.buyer.as_hex,
            "worker": job.worker.as_hex,
            "task": job.task,
            "evidence_url": job.evidence_url,
            "amount": int(job.amount),
            "status": job.status,
            "decision": job.decision,
            "reasoning": job.reasoning,
        }

    # ------------------------------------------------------------------
    # GenLayer dispute resolution
    # ------------------------------------------------------------------

    @gl.public.write
    def resolve_job(self, job_id: str) -> None:
        job = self.jobs.get(job_id)
        if job is None:
            raise gl.vm.UserError("Job not found")

        if job.status != "OPEN":
            raise gl.vm.UserError("Job is not open")

        if len(job.evidence_url) == 0:
            raise gl.vm.UserError("Worker must submit evidence")

        task = job.task
        evidence_url = job.evidence_url

        def evaluate():
            evidence = gl.nondet.web.get(evidence_url).body.decode("utf-8")

            prompt = f"""
You are evaluating an AI-agent service agreement.

TASK:
{task}

EVIDENCE URL:
{evidence_url}

EVIDENCE CONTENT:
{evidence[:12000]}

Return JSON with exactly:
{{
  "decision": "ACCEPT" or "REJECT",
  "reasoning": "short explanation"
}}

ACCEPT only when the evidence reasonably demonstrates that the worker
satisfied the stated task. REJECT when the evidence is insufficient,
contradictory, inaccessible, or clearly fails the task.
"""

            response = gl.nondet.exec_prompt(prompt, response_format="json")

            return {
                "decision": response["decision"],
                "reasoning": response["reasoning"],
            }

        result = gl.eq_principle.prompt_comparative(
            evaluate,
            principle=(
                '`decision` must be exactly the same. '
                '`reasoning` may differ.'
            ),
        )

        decision = result["decision"]

        if decision != "ACCEPT" and decision != "REJECT":
            raise gl.vm.UserError("Invalid resolver decision")

        job.decision = decision
        job.reasoning = result["reasoning"]

        if decision == "ACCEPT":
            job.status = "RESOLVED_ACCEPTED"
            worker = self.agents[job.worker]
            worker.completed_jobs = worker.completed_jobs + u256(1)
            worker.reputation = worker.reputation + self.SUCCESS_REWARD

            self._pay(job.worker, job.amount)
        else:
            job.status = "RESOLVED_REJECTED"
            worker = self.agents[job.worker]
            worker.failed_jobs = worker.failed_jobs + u256(1)

            if worker.reputation > self.FAILURE_PENALTY:
                worker.reputation = worker.reputation - self.FAILURE_PENALTY
            else:
                worker.reputation = u256(0)

            self._pay(job.buyer, job.amount)

    def _pay(self, recipient: Address, amount: u256) -> None:
        if amount == u256(0):
            return

        @gl.evm.contract_interface
        class Recipient:
            class View:
                pass

            class Write:
                pass

        # External value transfers are finalized by GenLayer.
        Recipient(recipient).emit_transfer(value=amount)
