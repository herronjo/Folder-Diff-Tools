"""
Copyright (C) 2026 Joshua Herron

This program is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, see <https://www.gnu.org/licenses/>.
"""

import sys
import os
from pathlib import Path
from shutil import copy2

if __name__ == '__main__':
	if (len(sys.argv) != 5):
		print(f'Usage: {sys.argv[0]} <source_folder_1> <source_folder_2> <folder_diff_tsv> <output_update_diff_folder>')
		quit()
	
	# Make sure args are valid.
	dir1 = Path(sys.argv[1])
	if not dir1.is_dir():
		if dir1.is_file():
			print(f'Error: "{sys.argv[1]}" is a file, not a directory.')
		else:
			print(f'Error: directory "{sys.argv[1]}" does not exist.')
		quit()
	dir2 = Path(sys.argv[2])
	if not dir2.is_dir():
		if dir2.is_file():
			print(f'Error: "{sys.argv[2]}" is a file, not a directory.')
		else:
			print(f'Error: directory "{sys.argv[2]}" does not exist.')
		quit()
	dir3 = Path(sys.argv[4])
	if dir3.is_file():
		print(f'Error: "{sys.argv[2]}" is a file, not a directory.')
		quit()
	dir3.parent.mkdir(exist_ok=True, parents=True)
	if Path(sys.argv[3]).is_dir():
		print(f'Error: "{sys.argv[3]}" is a directory.')
		quit()
	
	Path(sys.argv[3]).parent.mkdir(exist_ok=True, parents=True)
	with open(sys.argv[3], 'rt', encoding='utf-8') as diff_tsv:
		for i, line in enumerate(diff_tsv):
			if (i > 0): # Skip header row.
				split = line.split('\t')
				old_path = split[0]
				old_size = int(split[1]) if (split[1] != '') else 0
				old_hash = split[2]
				new_path = split[3]
				new_size = int(split[4]) if (split[4] != '') else 0
				new_hash = split[5]
				modification = split[6].rstrip('\r\n')
				if (modification == 'Changed' or modification == 'Added'):
					print(f'Copying "{new_path}"...')
					Path(os.path.join(dir3,new_path)).parent.mkdir(exist_ok=True, parents=True)
					copy2(os.path.join(dir2,new_path), os.path.join(dir3,new_path))
	print('Done!')
