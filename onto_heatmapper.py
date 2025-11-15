import pandas as pd
import seaborn as sns
import numpy as np
import matplotlib.pyplot as mplp

#Katherine Lu, Madzima Lab, UW Bothell
#Last edit: Feb 26 2021
#The purpose of onto_heatmapper is to generate a heat map with clustering using gene 
#ontological data in the form of an Excel file with one column for gene ID, one column
#for gene function, one column for gene frequency, and one column for treatment or 
#behavior category.

#HOW TO USE

#Make your input file in the format below. Remember to change strings when changing input
#files, as needed. 

#To switch between log and frequency clustering, change log string on line 43 to "Y" or "N".

#The output will be one nonclustered heat map as a side effect of other
#functions, one clustered heat map, and a list of GO terms and descriptions in the 
#command window.

#To make the finished heat map, edit the command window list and clustered figure together.


data = "20210306_BP_GO terms_significant_ for Groups E-H up and down combined_corrected.xlsx"
#data is the file name of the Excel spreadsheet for processing.
#Change string to process different files.
gene_ID = "GO_acc"
#gene_ID is the column title for gene names, IDs, or categories.
#Change string to current spreadsheet's gene column title.
gene_func = "Term"
#gene_func is the column title for gene functions, roles, or descriptions.
#Change string to current spreadsheet's function column title.
gene_percent = "Frequency (%)"
#gene_percent is the column title for any gene related numerical values.
#Change string to current spreadsheet's number column title.
category = "Sample"
#sample is the column title for treatments or behaviors.
#Change string to current spreadsheet's treatment column title.
log = "Y"
#Change log to Y for a figure in log scale or N for base frequency scale.



def excel_getter(data):
#the purpose of excel_getter is to make an excel sheet into a pandas dataframe
	frame = pd.read_excel(data, index_row = 0)
	if log == "Y":
		frame["gene_log"] = np.log(frame[gene_percent])
	return frame
	
	
	
def frame_setter(data):
#the purpose of frame_setter is to make a pivot table for a meaningful heatmap
	frame = excel_getter(data)
	if log == "N":
		heat_frame = frame.pivot_table(index = gene_ID, columns = category, values = gene_percent)
	if log == "Y":
		heat_frame = frame.pivot_table(index = gene_ID, columns = category, values = "gene_log")
	return heat_frame

"""

def row_setter(data):
#Trying to recluster based on other parameters. 
#Maybe I should make another script for this.
	heat_frame = frame_setter(data)
	cat_col = heat_frame[category]
	cat_series = cat_col.squeeze()
	order_cat = cat_series.sort()
	return order_cat

"""


	
def ordermapper(data):
#the purpose of ordermapper is to make a heatmap
#This version of the heatmapper function does not have in-built clustering.
#I made a redundant heat map intentionally. I need it for generating yticklabels.
	heat_frame = frame_setter(data)
	order_map = sns.heatmap(heat_frame, cmap = "coolwarm", yticklabels = True)
	return order_map
	

	

def heatmapper(data):
#The purpose of heatmapper is to make a heatmap
#This version of the heatmapper function has in built clustering, but the masking may
# cause problems.
	heat_frame = frame_setter(data)
	mask_val = 0.000004
	fill_frame = heat_frame.fillna(mask_val)
	heat_map = sns.clustermap(fill_frame, cmap = "coolwarm", mask = fill_frame == mask_val, yticklabels = True)
	mplp.setp(heat_map.ax_heatmap.get_xticklabels(), rotation = 0, fontsize = 10)
	mplp.setp(heat_map.ax_heatmap.get_yticklabels(), rotation = 0, fontsize = 7)
	#mplp.figure(figzise = (20, 20))
	return heat_map



def index_labeller(data):
#The purpose of index_labeller is to generate a side table of gene ontology terms and
#their descriptions in the command window.
	order_map = ordermapper(data)
	labels = ([ID.get_text() for ID in order_map.get_yticklabels()])
	frame = excel_getter(data)
	ref_frame = frame[[gene_ID, gene_func]]
	order_frame = ref_frame.sort_values(by = gene_ID)
	long_frame = order_frame.drop_duplicates(subset = None, keep = "first", inplace = False)
	short_frame = long_frame.loc[long_frame[gene_ID].isin(labels)]
	digit_frame = short_frame.reset_index()
	heat_map = heatmapper(data)
	cluster_order = heat_map.dendrogram_row.reordered_ind
	cluster_reframe = digit_frame.reindex(cluster_order)
	short_reframe = cluster_reframe[[gene_ID, gene_func]]
	pd.set_option("display.max_rows", None, "display.max_columns", None)
	print (short_reframe)
	return short_reframe
	
	

index_labeller(data)
mplp.show()

