## MD File to Microsoft Word file Generator.

# Target in brief - create a python app where we can generate .docx files based on the given .md file.

## Included features

1. python program should be able execute using command on cli with multiple arguments
   Ex: docx-generator.py -f {generated_file_name} -t {predefined_template_id}
2. projecty folder structure.
   1. All files related to python program should nested inside a folder called app
   2. resources folder is out of the app folder, where should have the .md file to read, and convert to a docx
   3. inside resources/images where images should be, and these images should import into the docx file, based on the image file name mentioned on the md file.
      ex: if md file contains something like this : <img src='test1.png' alt='figure 1.1 - Five number summary of dataset'> then this data should be used to find the correct image based on the given name, from the resources/images folder. and use alt value as the caption of the image when inserting to the docx file.
3. this application should have another folder outside the app folder, which is named as config. inside it can have another folder called template. inside template. keep .conf files as key=value pairs. which should maintain a template we should be able to re-use to generate new templates. purpose of this templates are, to beautify / format the docx file. it could hold main font, size, sub font type, size, enable footer numbering, etc. each template file should hold an id value unique to each file, where we can provide on the python programm start as an argument -t predefined_template_id (ex: 1). at the begining of the implementation lets create 3 different templates. keep in mind this program has its limitations, all fies should maintain a professional / academic report template. there could be slight differences on each template, mainly as a style component.
4. there should be another folder called result outside the app folder. where the generated docx file should record.
