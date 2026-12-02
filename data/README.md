\# Open University Learning Analytics Dataset (OULAD)



\## Dataset Source



The Open University Learning Analytics Dataset contains student demographic information, registration records, assessment results and Virtual Learning Environment (VLE) interactions.



Original provider: The Open University, United Kingdom.



Dataset repository:

https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset



Original publication:

https://doi.org/10.1038/sdata.2017.171



\## Licence



Creative Commons Attribution 4.0 International (CC BY 4.0).



The dataset may be used and adapted with appropriate attribution. Raw student-level records are excluded from this repository as a precautionary privacy and repository management measure.



\## Required Files



\- assessments.csv

\- courses.csv

\- studentAssessment.csv

\- studentInfo.csv

\- studentRegistration.csv

\- studentVle.csv

\- vle.csv



\## Dataset Download



From the project root, run:



`powershell -ExecutionPolicy Bypass -File scripts\\download\_data.ps1`



The script downloads and extracts the required OULAD CSV files into the data directory if they are missing. Existing files will not be overwritten.



\## Privacy Considerations



OULAD contains de-identified student identifiers. However, demographic and behavioural attributes may introduce privacy risks. Student identifiers are used for internal record linkage and excluded from model predictors.



\## Citation



J. Kuzilek, M. Hlosta, and Z. Zdrahal, “Open University Learning Analytics dataset,” Scientific Data, vol. 4, Art. no. 170171, 2017, doi: 10.1038/sdata.2017.171.

