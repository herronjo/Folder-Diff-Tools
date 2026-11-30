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
from hashlib import file_digest
from shutil import copy2

HASH_ALGORITHM = 'sha256'
IGNORE_WARNINGS = False

class FileHash:
	def __init__(self, path: Path, s256hash: str):
		self.path = path
		self.s256hash = s256hash
		self.size = os.path.getsize(path)
		self.relative = ''

	def setRelative(self, dir: Path):
		self.relative = str(self.path.relative_to(dir)).replace('\\', '/')

def hashFile(f: Path) -> FileHash:
	with open(f, 'rb') as fd:
		digest = file_digest(fd, HASH_ALGORITHM).hexdigest()
		return FileHash(f, digest)

if __name__ == '__main__':
	if (len(sys.argv) != 4):
		print(f'Usage: {sys.argv[0]} <base_folder> <trimmed_update_folder> <folder_diff_tsv>')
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
	file3 = Path(sys.argv[3])
	if not file3.is_file():
		if file3.is_dir():
			print(f'Error: "{sys.argv[3]}" is a directory, not a file.')
		else:
			print(f'Error: file "{sys.argv[3]}" does not exist.')
		quit()
	
	explicit_files: list[str] = []
	implied_unchanged_files: list[str] = []
	# Parse the TSV file, and don't change anything yet!
	with open(file3, 'rt', encoding='utf-8') as diff_tsv:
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
				if (old_path != ''):
					explicit_files.append(old_path)
				else:
					explicit_files.append(new_path)
				
				# Verify file existence and hashes.
				# Some of these checks are redundant, assuming the user should verify the file hashes in the update directory afterwards regardless.
				if (modification == 'Removed' or modification == 'Moved'):
					# Check old file in new dir
					p = Path(os.path.join(dir2,old_path))
					if p.is_file() or p.is_dir():
						print(f'Warning: {modification} file "{old_path}" seems to exist in update directory?')
						if not IGNORE_WARNINGS:
							quit()
					# Check new file in new dir
					moved_file_verified_at_new_path = False
					if (modification == 'Moved'):
						p = Path(os.path.join(dir2,new_path))
						if p.is_file():
							f = hashFile(p)
							if (f.size == new_size and f.s256hash == new_hash):
								# This is fine, don't throw an error.
								print(f'Info: {modification} file "{new_path}" already exists in update directory, but matches the expected hash.')
								moved_file_verified_at_new_path = True
							else:
								print(f'Error: {modification} file "{new_path}" already exists in update directory, and doesn\'t match the expected hash?')
								quit()
						elif p.is_dir():
							print(f'Error: {modification} file "{new_path}" already exists in update directory?')
							quit()
					# Check old file in old dir
					p = Path(os.path.join(dir1,old_path))
					if not p.is_file():
						if (modification == 'Removed'):
							print(f'Warning: {modification} file "{old_path}" doesn\'t exist in base directory?')
							if not IGNORE_WARNINGS:
								quit()
						else: #if (modification == 'Moved):
							if moved_file_verified_at_new_path:
								print(f'Warning: {modification} file "{old_path}" doesn\'t exist in base directory? (But the correct file already existed in the update directory.)')
								if not IGNORE_WARNINGS:
									quit()
							else:
								print(f'Error: {modification} file "{old_path}" doesn\'t exist in base directory?')
					else:
						f = hashFile(p)
						if not (f.size == old_size and f.s256hash == old_hash):
							if (modification == 'Removed'):
								print(f'Warning: {modification} file "{old_path}" hash doesn\'t match.')
								if not IGNORE_WARNINGS:
									quit()
							else: #if (modification == 'Moved'):
								if moved_file_verified_at_new_path:
									print(f'Warning: {modification} file "{old_path}" hash doesn\'t match. (But the correct file already existed in the update directory.)')
									if not IGNORE_WARNINGS:
										quit()
								else:
									print(f'Error: {modification} file "{old_path}" hash doesn\'t match.')
									quit()
				elif (modification == 'Added' or modification == 'Changed'):
					# Check new file in new dir
					p = Path(os.path.join(dir2,new_path))
					if p.is_file():
						f = hashFile(p)
						if not (f.size == new_size and f.s256hash == new_hash):
							print(f'Error: {modification} file "{new_path}" in update directory has wrong hash.')
							quit()
					else:
						print(f'Error: {modification} file "{new_path}" does not exist in update directory?')
						quit()
					# Check new file in old dir
					p = Path(os.path.join(dir1,new_path))
					if (modification == 'Added'):
						if p.is_file() or p.is_dir():
							print(f'Warning: {modification} file "{new_path}" exists in base directory?')
							if not IGNORE_WARNINGS:
								quit()
					else: #if (modification == 'Changed')
						if p.is_file():
							f = hashFile(p)
							if not (f.size == old_size and f.s256hash == old_hash):
								print(f'Warning: {modification} file "{old_path}" in base directory has wrong hash.')
								if not IGNORE_WARNINGS:
									quit()
						else:
							if p.is_dir():
								print(f'Warning: {modification} path "{old_path}" in base directory is a folder, not a file.')
							else:
								print(f'Warning: {modification} path "{old_path}" in base directory doesn\'t exist.')
							if not IGNORE_WARNINGS:
								quit()
				else:
					if (modification != 'Unchanged'):
						print(f'Error: Unknown modify operation "{modification}"')
						quit()
	
	# Check base and update directories for files not mentioned
	for p in dir1.rglob('*'):
		if p.is_file():
			relative = str(p.relative_to(dir1)).replace('\\', '/')
			if (relative not in explicit_files):
				implied_unchanged_files.append(relative)
	for p2 in dir2.rglob('*'):
		if p2.is_file():
			relative = str(p2.relative_to(dir2)).replace('\\', '/')
			if (relative not in explicit_files):
				if (relative in implied_unchanged_files):
					# Supposedly this file hasn't changed. Verify that.
					f2 = hashFile(p2)
					p1 = Path(os.path.join(dir1,relative))
					f1 = hashFile(p1)
					if (f1.size == f2.size and f1.s256hash == f2.s256hash):
						print(f'Warning: Implicitly unchanged file "{relative}" already exists in both base directory and update directory, but the hashes match.')
						if not IGNORE_WARNINGS:
							quit()
					else:
						print(f'Error: Implicitly unchanged file "{relative}" already exists in both base directory and update directory, with different hashes.')
						quit()
		else: #if p2.is_dir():
			relative = str(p2.relative_to(dir2)).replace('\\', '/').rstrip('/')
			if (relative in implied_unchanged_files):
				print(f'Error: Implicitly unchanged file "{relative}" is a file in base directory but is a folder in update directory.')
				quit()
		
	# Walk through the TSV file again, this time to apply changes.
	with open(file3, 'rt', encoding='utf-8') as diff_tsv:
		for i, line in enumerate(diff_tsv):
			if (i > 0): # Skip header row.
				split = line.split('\t')
				old_path = split[0]
				old_size = int(split[1]) if (split[1] != '') else -1
				old_hash = split[2]
				new_path = split[3]
				new_size = int(split[4]) if (split[4] != '') else -1
				new_hash = split[5]
				modification = split[6].rstrip('\r\n')
				if (modification == 'Moved' or modification == 'Unchanged'):
					p1 = Path(os.path.join(dir1,old_path))
					p2 = Path(os.path.join(dir2,new_path))
					# Doing just a simple check here, as the script already checked the complicated bits.
					if not p2.is_file():
						print(f'Copying "{new_path}" ({modification})...')
						p2.parent.mkdir(exist_ok=True, parents=True)
						copy2(p1,p2)
	
	# Copy over the implicitly unchanged files.
	for old_path in implied_unchanged_files:
		p1 = Path(os.path.join(dir1,old_path))
		p2 = Path(os.path.join(dir2,old_path))
		# Doing just a simple check here, as the script already checked the complicated bits.
		if not p2.is_file():
			print(f'Copying "{old_path}" (Unchanged)...')
			p2.parent.mkdir(exist_ok=True, parents=True)
			copy2(p1,p2)
	
	print('Done!')
