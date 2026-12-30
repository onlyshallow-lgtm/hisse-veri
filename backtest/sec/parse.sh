Z=/mnt/user-data/uploads/sec; O=/root/lab/fs; mkdir -p $O
one(){ y=$1; unzip -p $Z/${y}q1.zip sub.txt | awk -F'\t' 'NR==1{for(i=1;i<=NF;i++)h[$i]=i;next} $h["form"]~/^10-(K|Q|KT|K405)(\/A)?$/{print $h["adsh"]"\t"$h["cik"]"\t"$h["name"]"\t"$h["sic"]"\t"$h["form"]"\t"$h["period"]"\t"$h["fye"]"\t"$h["fp"]"\t"$h["filed"]"\t"$h["instance"]"\t"$h["prevrpt"]}' > $O/sub_$y.tsv
unzip -p $Z/${y}q1.zip num.txt | awk -F'\t' -v S=$O/sub_$y.tsv -v T=$O/tags.txt 'BEGIN{while((getline l<S)>0){split(l,a,"\t");k[a[1]]=1} while((getline l<T)>0)g[l]=1} NR==1{for(i=1;i<=NF;i++)h[$i]=i;next} ($1 in k)&&($2 in g)&&$h["segments"]==""&&$h["coreg"]==""{print $1"\t"$2"\t"$h["ddate"]"\t"$h["qtrs"]"\t"$h["uom"]"\t"$h["value"]}' > $O/num_$y.tsv; echo $y $(wc -l < $O/sub_$y.tsv) $(wc -l < $O/num_$y.tsv); }
export -f one; export Z O
seq 2010 2026 | xargs -P2 -I{} bash -c 'one {}'
