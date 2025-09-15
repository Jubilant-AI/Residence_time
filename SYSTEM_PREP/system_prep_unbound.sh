script_d="path/to/scripts/folder/"

### --- LIG parametrization --- ##
mkdir -p unbound
cd unbound
# copy martini* cg.pdb LIG.* from bound system to the current folder
cp ../martini* ../cg.pdb ../LIG.* .

# source 'conda/path/' activate cg_param
gmx editconf -f LIG.gro -translate 0 2 0 -o LIG_out.gro # translating ligand outside the pocket (check the vector)

gmx editconf -f LIG_out.gro -o LIG_out.pdb

grep ATOM cg.pdb > temp && mv temp cg.pdb
grep -v LIG cg.pdb > temp && mv temp cg.pdb
echo TER >> cg.pdb
cat LIG_out.pdb >> cg.pdb
echo END >> cg.pdb

python2 ${script_d}insane.py -f cg.pdb -o CG_complex.gro -p CG_complex.top -pbc cubic -salt 0.15 -sol W -d 2.0

cat ${script_d}CG_complex_template.top > temp.top
tail -n3 CG_complex.top >> temp.top
mv temp.top CG_complex.top

sed -i 's/NA+/NA /g' CG_complex.gro
sed -i 's/CL-/CL /g' CG_complex.gro
sed -i 's/NA+/NA /g' CG_complex.top
sed -i 's/CL-/CL /g' CG_complex.top


### This unbound system is ready to run
