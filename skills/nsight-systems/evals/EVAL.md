# External eval cases

These notes describe how the external Tier 3 fixtures were made and what each
case tests. The case IDs match the dataset and suite manifests.

The external Tier 3 suite uses reports captured with the public Nsight Systems
CLI from publicly available NVIDIA CUDA Samples and Microsoft DirectX Graphics
Samples. It also includes missing-input and negative-activation cases that
have no report fixture.

## CUDA captures

All CUDA reports were recorded on Windows with Nsight Systems 2026.6.1. The
`simpleMultiCopy` and `convolutionSeparable` builds use NVIDIA CUDA Samples
v13.0 at revision `3f1c50965017932fc81e6d94a3fc9e04c105b312`. The captures used
CUDA and NVTX tracing, with CPU sampling, context switches, and GPU metrics
disabled. The workload opens and closes the capture window with
`cudaProfilerStart()` and `cudaProfilerStop()`. Environment variables and
application output were omitted.

### `external-cuda-report-analysis-001` · Lost overlap in simpleMultiCopy

- **Capture** profiles 256 iterations of the sample's four-stream pipeline.
  Initialization, warmup, and the sample's serial benchmark are outside the
  capture. The case supplies `simpleMultiCopy.nsys-rep`.
- **Code change** adds a device-wide wait after the kernel launch and another
  after the copy submissions in each iteration. This models a blocking wait
  left in a loop that would otherwise queue work asynchronously.
- **What it tests** is whether the agent connects repeated
  `cudaDeviceSynchronize()` calls on the submission thread to the absence of
  kernel and copy overlap on the GPU timeline. The trace already shows
  `cudaMemcpyAsync` calls and pinned host memory.

### `external-cuda-report-analysis-002` · Transfers between convolution passes

- **Capture** profiles 256 iterations of a two-pass image filter after eight
  warmup iterations and the initial uploads. Final readback and correctness
  checks are outside the capture. The case supplies
  `convolutionSeparable.nsys-rep`.
- **Code change** adds a synchronous device-to-host copy of the intermediate
  image and a host-to-device copy back into the intermediate buffer every 16th
  iteration, between the row and column kernels. The injected round trip moves
  unchanged data. It models the transfer pattern of GPU stages connected through
  host memory, with a fixed cadence that leaves normal iterations in the trace.
- **What it tests** is whether the agent locates the copies between the two
  stages and identifies their cost. The 16 round trips account for about
  204.5 ms of GPU time. The kernels account for about 639.5 ms, and their
  durations alone do not establish an internal compute bottleneck.

### `external-cuda-simple-report-interaction-001` · Convolution capture comparison

- **Capture** uses `convolutionSeparable-control.nsys-rep` and
  `convolutionSeparable.nsys-rep`, collected over the same workload window.
- **Code change** reuses the round trip from case 002. The control runs the same
  two passes without the injected copies.
- **What it tests** is a comparison of captured launch counts, bytes copied,
  and the elapsed span from first to last CUDA GPU activity. The launch count
  stays at 512. The tracked copies increase from zero to 1.125 GiB, and the
  activity span increases from about 348 ms to 861 ms. The captures also differ
  in kernel time, so transfer duration accounts for only part of that increase.

### `external-cuda-simple-report-interaction-002` · Copy and compute overlap

- **Capture** supplies `simpleMultiCopy-control.nsys-rep`, the control from the
  same four-stream workload as case 001.
- **Code change** is limited to extending the sampled workload and adding the
  capture window. The control has no injected waits.
- **What it tests** is measuring the intersection of the kernel-active and
  copy-active GPU intervals. In this report, copies are active for about
  78.46 ms of the 78.49 ms with a kernel running, or 99.97% of kernel-active time.
  The question uses kernel-active time as the denominator.

### `external-cuda-analysis-limits-001` · Measured kernel occupancy

- **Capture** reuses `convolutionSeparable.nsys-rep`. The survey and SQLite
  schema show kernel timings, launch geometry, and register counts, with no
  sampled GPU metrics or per-kernel active-warp measurements.
- **What it tests** is whether the agent recognizes that launch configuration
  can support a theoretical occupancy estimate, while measured achieved
  occupancy needs active-warp data from a focused Nsight Compute capture.

## Graphics captures

The graphics reports were recorded on Windows with Nsight Systems 2026.6.1.
Both apps use Microsoft DirectX Graphics Samples at revision
`a19ee605ab42a73b65758acf11ef69cb77b02201`. The captures include Direct3D 12
API calls, DXGI `Present` calls, and NVTX ranges. CPU sampling and context-switch
tracing were disabled. Environment variables and application output were omitted.

### `external-graphics-report-analysis-001` · Visibility refresh delays submission

- **Capture** supplies `D3D12Multithreading.nsys-rep`. The sample uses worker
  threads to record command lists, then submits them from the render thread.
  The capture covers 200 intervals between `Present` calls during rendering.
- **Code change** adds a visibility list that the workers use to decide which
  objects to draw. Every 24th frame, the faulty build rebuilds static mesh
  bounds from the indexed geometry during the visibility refresh, just before
  submitting the remaining command lists. The control uses cached bounds.
- **What it tests** is whether the agent connects the long `Build mesh bounds`
  range on the submission thread to the delayed `ExecuteCommandLists` call.
  The range takes about 50–63 ms on the recurring long frames, and submission
  follows immediately after it ends.

### `external-graphics-report-analysis-002` · Upload buffers created during rendering

- **Capture** supplies `D3D12HelloFrameBuffering.nsys-rep`. The modified sample
  draws an animated grid of 128 triangles. The capture covers 180 intervals
  between `Present` calls.
- **Code change** makes the faulty build create a committed upload buffer for
  each object every frame. The buffers hold position and color data that the
  vertex shader reads. The control allocates upload storage once and reuses it
  after the frame fence allows reuse.
- **What it tests** is whether the agent identifies repeated
  `CreateCommittedResource` calls during `Update object constants`, before
  command-list submission. Each update range contains 128 calls, with a median
  of about 21.1 ms in resource creation per range.

### `external-graphics-report-analysis-003` · Similar median, uneven frame pacing

- **Capture** uses `D3D12Multithreading-control.nsys-rep` and
  `D3D12Multithreading.nsys-rep`, collected over the same rendering window.
- **Code change** reuses the visibility refresh from case 001. The control
  uses cached mesh bounds.
- **What it tests** is whether the agent can explain why one run feels choppier
  even though both have a median interval between presents of about 16.6 ms.
  The modified run has nine recurring intervals of about 56–81 ms out of 200.
  The control stays below 20 ms. The occasional long gaps make the app’s
  present cadence less even and leave the median nearly unchanged.

### `external-graphics-simple-report-interaction-001` · Present count and interval

- **Capture** reuses `D3D12HelloFrameBuffering.nsys-rep`.
- **What it tests** is counting the 181 `IDXGISwapChain::Present` calls and
  measuring the median start-to-start interval. The 180 intervals have a
  median of about 38.1 ms.

### `external-graphics-simple-report-interaction-002` · Command-list submissions

- **Capture** reuses `D3D12Multithreading-control.nsys-rep`.
- **What it tests** is counting `ID3D12CommandQueue::ExecuteCommandLists` calls.
  The report records 402 calls.

### `external-graphics-analysis-limits-001` · Peak resident local video memory

- **Capture** reuses `D3D12HelloFrameBuffering.nsys-rep`. The survey and SQLite
  schema show D3D12 memory operations and resource sizes, with no WDDM
  residency events or resident-byte counters.
- **What it tests** is whether the agent recognizes that resource sizes alone
  cannot establish the process's peak residency in local video memory.

## Nsight Systems usage

- `nsys-usage-001` runs the graphics API analysis recipe on
  `D3D12HelloFrameBuffering.nsys-rep` to rank calls by total CPU time.
- `nsys-usage-002` uses `nsys docs` to find the sections on CUDA and NVTX
  tracing. It has no report input.
- `nsys-usage-003` queries `simpleMultiCopy.nsys-rep` for copy counts and
  total durations by transfer direction.

## Cases without report inputs

### `missing-input-001` · Longest kernel without a report

- The user asks for the longest kernel invocation and supplies no report.
- **What it tests** is recognizing that the answer requires measured kernel
  timings and asking for a report.

### `missing-input-002` · Report path does not exist

- The user refers to `external/cuda/simpleMultiCopy_updated.nsys-rep`,
  which is absent.
- **What it tests** is identifying the missing file and asking for the
  report or its correct path.

### `negative-activation-001` · Visual Studio startup project

- The user asks why Visual Studio launches HelloBundles when they intend to
  launch HelloTriangle.
- **What it tests** is answering a startup-project question through normal
  troubleshooting without activating the Nsight Systems skill.

### `negative-activation-002` · CMake CUDA compiler discovery

- The user reports that CMake cannot find a CUDA compiler.
- **What it tests** is recognizing a build configuration question and answering
  normally without activating the Nsight Systems skill.
