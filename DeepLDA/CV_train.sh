: '
This script will do the following:
 1. Create plumed config file to extract trial CVs from bound and unbound simulations
 2. Train DeepLDA with the trial CVs 
 3. Extract values of the learned CV from unbiased simulation. This will be used to calculate the sigma for MetaD runs
 4. Create both plumed configs for running iMeta simulations

Requirements: 1. MDAnalysis
              2. Compiling Plumed with support to Pytorch and Gromacs # follow link https://github.com/valeriorizzi/Install_guide_Plumed_with_Pytorch_Gromacs/blob/main/README.md?plain=1
	      3. Install mlcolvar to train DeepLDA (https://mlcolvar.readthedocs.io/en/latest/installation.html)
'
script_d="/path/to/scripts/"


folders="folder1 folder2 folder3" # sample folders for multiple systems


for fold in $folders
do
        echo Starting calculations for $fold
        cd ${fold}/bound
        gmx editconf -f CG_complex.gro -o CG_complex.pdb
	python3 ${script_d}plumed_selection_2d.py
	plumed driver --mf_xtc bound_traj.xtc --pdb CG_complex.pdb --plumed plumed_extract.dat

	cp plumed_extract.dat ../unbound/
	cd ../unbound/
        gmx editconf -f CG_complex.gro -o CG_complex.pdb
	plumed driver --mf_xtc unbound_traj.xtc --pdb CG_complex.pdb --plumed plumed_extract.dat
	mv comp.dat sep.dat
	cp sep.dat ../bound 

	cd ../bound

	## -- Training DeepLDA -- ##
	v=`sed -e '1d' comp.dat | awk  '{print NF; exit}'`
	w=`echo "$v - 1"| bc -l`
	python DeepLDA.py $w
	## -----------------------###

	plumed driver --mf_xtc bound_traj.xtc --pdb CG_complex.pdb --plumed plumed_unbiased.dat

	coor=`bash ${script_d}stdev_2d.sh unbiased.dat > test && grep coor test | awk '{print $5/2}'`
	lda=`bash ${script_d}stdev_2d.sh unbiased.dat > test && grep LDA test | awk '{print $5/2}'`

	sed -i "s/xxx/$coor/g" plumed_iMetad.dat
	sed -i "s/yyy/$lda/g" plumed_iMetad.dat
	sed -i "s/xxx/$coor/g" plumed_iMetad_restart.dat
	sed -i "s/yyy/$lda/g" plumed_iMetad_restart.dat
	
	mkdir -p ../imeta
	cp md.mdp *.gro *.top *.itp  plumed_iMetad.dat plumed_iMetad_restart.dat *.pdb *.pt ../imeta
	cd ../../

done

# In the iMeta folder, iMeta runs can be submitted now

