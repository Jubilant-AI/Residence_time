script_d="path/to/scripts/folder/"

### --- LIG parametrization --- ##
#This script will call cg_param_m3_sdf.py to parametrize LIG, and CG mapping according to LIG-bound pose.
# Installation: conda create -c rdkit -n cg_param rdkit numpy scipy requests
# source 'conda/path/' activate cg_param
# Input: LIG.sdf (bound pose of the ligand)
python3 ${script_d}cg_param_m3_sdf.py LIG.sdf LIG.gro LIG.itp 0


### --- Secondary structure prediction necessary for marinization --- ##
mkdssp -i PRT.pdb -o output.dssp 
sed  -i '/!\*/d' output.dssp
ss=`python3 ${script_d}sec_strut.py` ## this extracts sequence of secondary structure elements

### --- CG modelling of Protein-LIG complex --- ###
## pip install vermouth
martinize2 -f PRT.pdb -o protein.top  -x cg.pdb -ss $ss -p backbone -ff martini3001 -elastic -ef 700.0 -el 0.5 -eu 0.9 -ea 0 -ep 0 -scfix -cys auto -maxwarn 1 ## check the non-lethal number of warnings if it is > 1
grep -v CONECT cg.pdb > temp && mv temp cg.pdb
grep -v END cg.pdb > temp && mv temp cg.pdb
gmx editconf -f LIG.gro -o LIG.pdb
printf "0" | gmx genrestr -f LIG.pdb -o POSRES_LIG.itp -fc 1000 1000 1000 
printf "0" | gmx genrestr -f cg.pdb -o POSRES.itp -fc 1000 1000 1000
cat LIG.pdb >> cg.pdb
echo END >> cg.pdb

python2 ${script_d}insane.py -f cg.pdb -o CG_complex.gro -p CG_complex.top -pbc cubic -salt 0.15 -sol W -d 2.0

cat ${script_d}CG_complex_template.top > temp.top
tail -n3 CG_complex.top >> temp.top
mv temp.top CG_complex.top

sed -i 's/NA+/NA /g' CG_complex.gro
sed -i 's/CL-/CL /g' CG_complex.gro
sed -i 's/NA+/NA /g' CG_complex.top
sed -i 's/CL-/CL /g' CG_complex.top


## This prepared system can now deployed for running simulation
