# Code for: Dataset of effective elastic properties of unidirectional T300/epoxy composites under periodic homogenization

This repository contains the key algorithmic functions used to generate the dataset described in the accompanying manuscript.

## Files

| File | Implements | Description |
|------|-----------|-------------|
| `fiber_placement.py` | Algorithm 1 | Hexagonal-seeded Monte Carlo fiber placement |
| `node_balance_check.py` | Algorithm 2 | Node-pairing pre-flight verification |
| `structured_sweep_mesh.py` | Section 4.5, Listing 1 | Structured sweep meshing with Z-edge locking |
| `easypbc_output_reader.py` | Listing 3 | EasyPBC output reader with axis remapping |
| `requirements.txt` | Environment | Python package dependencies for standalone execution |

## Requirements & Environment

### Standalone Python Execution

`fiber_placement.py` and `easypbc_output_reader.py` run on standard Python 3.8+ (or Python 2.7) without requiring Abaqus. For data post-processing and analysis, install dependencies via:

```bash
pip install -r requirements.txt
```

### Abaqus/CAE FE Execution
node_balance_check.py and structured_sweep_mesh.py execute directly within the Abaqus/CAE kernel:

- Abaqus/CAE 2021 or later (with built-in Python kernel)
- EasyPBC plugin (v1.4) installed in the Abaqus abaqus_plugins directory

## Notes

These files contain the algorithmic core of the data generation framework.
The batch orchestration wrapper (parameter reading, retry logic, CSV output)
is not included as it contains site-specific file paths and workstation
configuration. Researchers can integrate these functions into their own
Abaqus/Python workflows using the pseudocode (Algorithms 1-3) and code
listings provided in the manuscript.

## License

MIT License
