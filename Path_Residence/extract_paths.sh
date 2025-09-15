#!/bin/bash -x

mkdir -p paths

read -a cols <<< $(head -n 1 ../iMeta_1/COLVAR_iMetaD_1 | cut -d' ' -f3-)
        d_pl_column=0
        coor_column=0

        for col in "${!cols[@]}"; do
                if [[ "${cols[$col]}" == "d_pl" ]]; then
                        d_pl_column=$((col + 1))
                elif [[ "${cols[$col]}" == "coor" ]]; then
                        coor_column=$((col + 1))
                fi
        done

	printf "%s\n" "a BB" "1 | 13" "q" |  gmx make_ndx -f ../../bound/em.gro -o index.ndx
for FILE in ../iMeta_*/COLVAR_iMetaD_*; do
        a=`tail -n1 $FILE | awk -v v="$d_pl_column" '{print $v}'`
        b=`tail -n1 $FILE | awk -v v="$coor_column" '{print $v}'`
        if (( $(echo "$a >= 3.0" | bc -l)  && $(echo "$b <= 0.2" | bc -l) )); then
                echo $FILE
                echo $a $b
		
		filename=$(echo $FILE | cut -d"/" -f2)
		colvar=$(echo $FILE | cut -d"/" -f3)
		echo $filename

#		rm -f ../$filename/${filename}_merge.xtc
#		c=`ls ../$filename/*.xtc`
#		printf "0" | gmx trjcat -f $c -o ../$filename/${filename}_merge.xtc -n index.ndx

                grep -v FIELDS $FILE | awk '{for(i=2; i<=50; i++) printf "%s ", $i; print ""}' > paths/$colvar # we leave the 1st col as it is time column


#		cp $FILE paths 
	fi
done

