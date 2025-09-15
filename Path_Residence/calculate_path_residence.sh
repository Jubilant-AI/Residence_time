source /home/shikha/miniforge3/bin/activate deep_lda
: '
Follow original repo for more detail: https://github.com/dhimanray/DTW_Path_Classification

Requirment: pip install dtaidistance

'
bash -e extract_paths.sh  # copy colvar files that matches the committor condition for path analysis

## Choose the number CVs to be considered for pathway analysis
v=`sed -e '1d' ../../bound/comp.dat | awk  '{print NF; exit}'`
a=`echo "$v - 1"| bc -l`
echo $a

python3 pathways.py $a # this does the path-based distance matrix calculation using the DTW algorithm


##Calculate Silhouette score and filter the highest one and the corresponding number of medoids

python3 clustering.py # this calculate the ideal number of clusters

w=`sort -n -k2 silhouette.dat | tail -n1 | awk '{print $1}'`

python3 classification.py $w # this copys trajectories and colvars based on the number clusters calculated using the distance matrix

#printf "%s\n" "a BB" "1 | 13" "q" |  gmx_mpi make_ndx -f ../bound/em.gro -o index.ndx
#bash -e wrap_cluster.sh  # wrap all xtcs correspond to each cluster

python3 cluster_list.py # this calculates the residence time for each cluster

