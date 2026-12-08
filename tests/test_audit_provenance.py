import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from audit_provenance import attestation

VERIFIED = [{"verificationResult": {
    "signature": {"certificate": {"sourceRepositoryRef": "refs/tags/v1.2", "sourceRepositoryDigest": "abc123", "runInvocationURI": "https://github.com/o/p/actions/runs/1/attempts/1"}},
    "statement": {"predicate": {"buildDefinition": {"externalParameters": {"workflow": {"path": ".github/workflows/release.yml", "ref": "refs/tags/v1.2", "repository": "https://github.com/o/p"}}}}}}}]


def runner(returncode=0, stdout="", stderr=""):
    calls = []

    def run(args, **kwargs):
        calls.append(args)
        return subprocess.CompletedProcess(args, returncode, stdout, stderr)
    return run, calls


class AttestationTests(unittest.TestCase):
    def test_a_verified_attestation_names_its_workflow_ref_commit_and_run(self):
        run, calls = runner(stdout=json.dumps(VERIFIED))
        self.assertEqual(attestation("p.zip", "o/p", run=run), {"result": "verified", "workflow": ".github/workflows/release.yml", "ref": "refs/tags/v1.2", "commit": "abc123", "run": "https://github.com/o/p/actions/runs/1/attempts/1"})
        self.assertEqual(calls[0], ["gh", "attestation", "verify", "p.zip", "--repo", "o/p", "--format", "json"])

    def test_no_attestation_is_none_not_an_error(self):
        run, _ = runner(1, stderr="Error: HTTP 404: Not Found (https://api.github.com/repos/o/p/attestations/sha256:x)")
        self.assertEqual(attestation("p.zip", "o/p", run=run), {"result": "none"})

    def test_a_failed_check_or_odd_answer_is_an_error(self):
        run, _ = runner(1, stderr="Error: verifying with issuer \"sigstore.dev\"")
        self.assertEqual(attestation("p.zip", "o/p", run=run)["result"], "error")
        run, _ = runner(stdout="[]")
        self.assertEqual(attestation("p.zip", "o/p", run=run)["result"], "error")

        def missing(*args, **kwargs):
            raise FileNotFoundError("gh")
        self.assertEqual(attestation("p.zip", "o/p", run=missing)["result"], "error")

    def test_a_bad_repository_name_runs_nothing(self):
        run, calls = runner()
        for repo in (None, "o", "o/../p", "--repo/x", "o/p --x"):
            self.assertEqual(attestation("p.zip", repo, run=run)["result"], "error")
        self.assertEqual(calls, [])


if __name__ == "__main__":
    unittest.main()
