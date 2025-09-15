def extract_secondary_structure(dssp_file):
    secondary_structure = ""
    with open(dssp_file, 'r') as file:
        for line in file:
            if line.startswith("  #  RESIDUE AA STRUCTURE"):
                break
        for line in file:
            if line[16] == " " :
                secondary_structure += "C"
            else:
                secondary_structure += line[16]
# if the last residue is not considered for sec struct calculation
        #secondary_structure += "C" 
    return secondary_structure

dssp_file = "output.dssp"
secondary_structure = extract_secondary_structure(dssp_file)
print(secondary_structure)
