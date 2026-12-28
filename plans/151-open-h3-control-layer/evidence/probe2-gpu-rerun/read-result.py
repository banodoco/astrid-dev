"""Read the durable Probe 2 rerun result back out of the Modal Dict (CPU only, ~$0)."""
import modal

app = modal.App("astrid-r19-oh3-probe2-read")
results = modal.Dict.from_name("astrid-oh3-probe2-fused-results", create_if_missing=True)


@app.function(cpu=0.125, memory=256, timeout=120, retries=0, min_containers=0,
              max_containers=1, scaledown_window=2)
def read() -> str:
    return results["latest"]


@app.local_entrypoint()
def main() -> None:
    print("PROBE2R_STORED_JSON " + read.remote())
