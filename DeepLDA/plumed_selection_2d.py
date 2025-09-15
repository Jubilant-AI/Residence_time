import MDAnalysis as mda
from MDAnalysis.analysis.distances import distance_array

# Load the coarse-grained complex
u = mda.Universe("CG_complex.pdb")

# Select ligand and protein atoms
ligand = u.select_atoms("resname LIG")  # Replace 'LIG' with actual ligand residue name
protein = u.select_atoms("protein")

# Compute distances between ligand and protein atoms
distances = distance_array(ligand.positions, protein.positions)

# Identify protein atoms within 6 Å of the ligand
close_atom_indices = (distances < 6.0).nonzero()[1]
nearby_residues = protein[close_atom_indices].residues

# Extract unique residue identifiers
unique_residues = set((res.resid, res.resname) for res in nearby_residues)

# Extract BB atom indices for nearby residues
bb_atoms = []
bb_indices = []
for resid, resname in unique_residues:
    bb = u.select_atoms(f"resid {resid} and name BB and resname {resname}")
    if bb:
        bb_atoms.append((resname, resid, bb.indices[0]))
        bb_indices.append(bb.indices[0])

print("BB atom indices:", bb_indices)

# Ligand terminal atom indices
lig_atoms = [ligand.atoms[0].index, ligand.atoms[-1].index]

# Function to write PLUMED input files
def write_plumed_file(filename, include_deep=False, include_meta=False, restart=False):
    with open(filename, 'w') as file:
        if restart:
            file.write("RESTART\n")
        file.write("#MOLINFO STRUCTURE=em.pdb\n\n")

        # COM definitions
        file.write("# Center of mass of the ligand\n")
        file.write(f"r1: COM ATOMS={'-'.join([str(i+1) for i in lig_atoms])}\n")
        file.write("# Center of mass of the binding pocket\n")
        file.write(f"r2: COM ATOMS={','.join([str(i+1) for i in bb_indices])}\n\n")

        # Distance definitions
        res_list = []
        for resname, resid, index in sorted(bb_atoms, key=lambda x: x[1]):
            file.write(f"d_{resid}: DISTANCE ATOMS={index+1},r1\n")
            res_list.append(f"d_{resid}")
        file.write("d_pl: DISTANCE ATOMS=r1,r2\n\n")

        # Optional deep learning model
        if include_deep:
            file.write(f"deep: PYTORCH_MODEL FILE=./withTRACE.pt ARG={','.join(res_list)},d_pl\n")
            file.write(f"coor: COORDINATION GROUPA=1-{lig_atoms[0]} GROUPB={'-'.join([str(i+1) for i in lig_atoms])} R_0=0.3\n\n")

        # Optional MetaD section
        if include_meta:
            meta = """METAD ...
LABEL=metad
ARG=deep.node-0,coor SIGMA=xxx,yyy HEIGHT=1  BIASFACTOR=10 TEMP=300.0 PACE=700
GRID_MIN=-6,0 GRID_MAX=6.0,30 GRID_BIN=1000,1000
ACCELERATION
FILE=HILLS
... METAD

COMMITTOR ...
  ARG=d_pl,coor
  STRIDE=100
  BASIN_LL1=3.0,0
  BASIN_UL1=5.0,0.2
  FILE=commit.log FMT=%8.4f
... COMMITTOR
"""
            file.write(meta + "\n")

        # Print statement
        print_args = res_list + ["d_pl"]
        if include_deep:
            print_args += ["deep.node-0", "coor"]
        if include_meta:
            print_args += ["metad.*"]
        file.write(f"PRINT ARG={','.join(print_args)} STRIDE=10 FILE={'COLVAR_iMetaD' if include_meta else 'unbiased.dat'}\n")

# Write all required PLUMED files
write_plumed_file("extract.dat")
write_plumed_file("unbiased.dat", include_deep=True)
write_plumed_file("imeta.dat", include_deep=True, include_meta=True)
write_plumed_file("restart.dat",include_deep=True, include_meta=True, restart=True)

