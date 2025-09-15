
printf "17" | gmx trjconv -f ../../bound/em.gro -s ../../bound/em.tpr -n index.ndx  -o prt_lig.gro

for folder in cluster_*/
do
cd $folder
echo $folder 
cp ../index.ndx . 
#printf "17" | gmx trjconv  -s ../eq.gro -f ../eq.gro -o lig_prt.gro -n index.ndx

counter=0
for i in *xtc
do
name=`basename $i .xtc`

printf "1\n0" | gmx trjconv -pbc mol -center -ur compact -s ../../$name/iMeta_1.tpr -f $i -o temp.xtc -n index.ndx

printf "16\n17" | gmx trjconv -fit rot+trans -s ../../$name/iMeta_1.tpr -f temp.xtc -o ${name}_cen.xtc -n index.ndx
counter=$((counter + 1))
if [ $counter -eq 1 ]; then
cp ${name}_cen.xtc lig_prt_merged.xtc
else
gmx trjcat -f lig_prt_merged.xtc ${name}_cen.xtc -o  lig_prt_merged.xtc -cat
fi
rm -f temp.xtc ${name}_cen.xtc
done
cd ../

done
