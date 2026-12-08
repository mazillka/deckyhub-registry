"""Whether GitHub holds a signed build attestation for a release ZIP, made in the plugin's own repository.

`gh attestation verify` checks the Sigstore signature and that the signing workflow ran in that repository. A
verified attestation says which workflow built the file, from which commit and ref; it says nothing about what the
code does. No attestation means only that the author didn't publish one (most don't), not that the ZIP was changed.
"""
import json
import re
import subprocess

_REPO = re.compile(r'^[A-Za-z0-9](?:[A-Za-z0-9_.-]{0,98})/[A-Za-z0-9_][A-Za-z0-9_.-]{0,99}$')
_NONE = re.compile(r'HTTP 404|no attestations', re.IGNORECASE)


def attestation(zip_path: str, repo: str, run=subprocess.run) -> dict:
    """{result: verified, workflow, ref, commit, run} | {result: none} | {result: error, reason}."""
    if not isinstance(repo, str) or not _REPO.fullmatch(repo) or '..' in repo:
        return {'result': 'error', 'reason': 'invalid repository'}
    try:
        done = run(['gh', 'attestation', 'verify', zip_path, '--repo', repo, '--format', 'json'],
                   capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as error:
        return {'result': 'error', 'reason': f'attestation check unavailable: {type(error).__name__}'}
    if done.returncode != 0:
        return {'result': 'none'} if _NONE.search(done.stderr or '') else {'result': 'error', 'reason': 'attestation check failed'}
    try:
        result = json.loads(done.stdout)[0]['verificationResult']
        certificate = result['signature']['certificate']
        workflow = result['statement']['predicate']['buildDefinition']['externalParameters']['workflow']
    except (ValueError, LookupError, TypeError):
        return {'result': 'error', 'reason': 'attestation answer unreadable'}
    found = {'result': 'verified', 'workflow': workflow.get('path'), 'ref': certificate.get('sourceRepositoryRef'),
             'commit': certificate.get('sourceRepositoryDigest'), 'run': certificate.get('runInvocationURI')}
    return {key: value for key, value in found.items() if isinstance(value, str) and value}
