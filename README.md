# Code for: Effective elastic properties of unidirectional T300/epoxy
# composites from finite element homogenization

This folder contains the key algorithmic functions used to generate
the dataset described in the accompanying manuscript.

## Files

| File | Implements | Description |
|------|-----------|-------------|
| fiber_placement.py | Algorithm 1 | Hexagonal-seeded Monte Carlo fiber placement |
| node_balance_check.py | Algorithm 2 | Node-pairing pre-flight verification |
| structured_sweep_mesh.py | Section 4.5, Listing 1 | Structured sweep meshing with Z-edge locking |
| easypbc_output_reader.py | Listing 3 | EasyPBC output reader with axis remapping |

## Requirements

- fiber_placement.py: Python standard library only (no Abaqus needed)
- All other files: Abaqus/CAE 2021 or later with the EasyPBC plugin v1.4

## Notes

These files contain the algorithmic core of the data generation framework.
The batch orchestration wrapper (parameter reading, retry logic, CSV output)
is not included as it contains site-specific file paths and workstation
configuration. Researchers can integrate these functions into their own
Abaqus/Python workflows using the pseudocode (Algorithms 1-3) and code
listings provided in the manuscript.

## License

MIT License