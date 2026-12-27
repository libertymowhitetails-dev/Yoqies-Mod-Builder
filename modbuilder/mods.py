import io, struct, logging
from pathlib import Path
from deca.ff_adf import Adf
from deca.ff_rtpc import RtpcNode, rtpc_from_binary
from modbuilder import adf_profile
logger=logging.getLogger(__name__)
APP_DIR_PATH=ORG_DIR_PATH=MOD_PATH=None
def get_org_file(src_filename: str) -> Path:
  return ORG_DIR_PATH / src_filename

def get_modded_file(src_filename: str) -> Path:
  return MOD_PATH / src_filename

def update_file_at_offsets(src_filename: str, offsets: list[int], value: any, transform: str = None, format: str = None) -> None:
  dest_path = get_modded_file(src_filename)
  with open(dest_path, "r+b") as fp:
    for offset in offsets:
      # logger.debug(f"Value: {value}   Offset: {offset}   Transform: {transform}   Format: {format}")
      fp.seek(offset)
      if format:
        if format == "sint08":
          fp.write(struct.pack("h", value))
      else:
        if isinstance(value, str):
          fp.write(struct.pack(f"{len(value)}s", value.encode("utf-8")))
        elif isinstance(value, float):
          new_value = value
          if transform == "multiply":
            existing_value = struct.unpack('f', fp.read(4))[0]
            new_value = value * existing_value
            fp.seek(offset)
          fp.write(struct.pack("f", new_value))
        elif isinstance(value, int):
          new_value = value
          if transform == "add":
            existing_value = struct.unpack("i", fp.read(4))[0]
            new_value = value + existing_value
          elif transform == "multiply":
            existing_value = struct.unpack("i", fp.read(4))[0]
            new_value = round(value * existing_value)
          fp.seek(offset)
          fp.write(struct.pack("i", new_value))
      fp.flush()

def apply_updates_to_file(src_filename: str, updates: list[dict]):
  dest_path = get_modded_file(src_filename)
  with open(dest_path, "r+b") as fp:
    for update in updates:
      value = update["value"]
      offset = update["offset"]
      transform = update.get("transform")
      format = update.get("format")
      # logger.debug(f"Value: {value}   Offset: {offset}   Transform: {transform}   Format: {format}")
      if transform == "insert":
        insert_bytearray(fp, update)
      else:
        fp.seek(offset)
        if format:
          if format == "sint08":
            fp.write(struct.pack("h", value))
          if format == "uint08":
            fp.write(struct.pack("B", value))
        else:
          if isinstance(value, str):
            fp.write(struct.pack(f"{len(value)}s", value.encode("utf-8")))
          elif isinstance(value, bytes):
            fp.write(struct.pack(f"{len(value)}s", value))
          elif isinstance(value, float):
            new_value = value
            if transform == "multiply":
              existing_value = struct.unpack('f', fp.read(4))[0]
              new_value = value * existing_value
              fp.seek(offset)
            fp.write(struct.pack("f", new_value))
          elif isinstance(value, int):
            new_value = value
            if transform == "add":
              existing_value = struct.unpack("i", fp.read(4))[0]
              new_value = value + existing_value
            elif transform == "multiply":
              existing_value = struct.unpack("i", fp.read(4))[0]
              new_value = round(value * existing_value)
            fp.seek(offset)
            fp.write(struct.pack("i", new_value))
      fp.flush()

def open_rtpc(filename: Path) -> RtpcNode:
  with filename.open("rb") as f:
    data = rtpc_from_binary(f)
  root = data.root_node
  return root

def create_bytearray(values: any, data_format: str) -> bytearray:
  result = bytearray()
  if not isinstance(values, list):
    values = [values]
  if data_format == "bytes":
    for v in values:
      result += v
  if data_format == "uint08":
    for v in values:
      result += adf_profile.create_u8(v)
  if data_format == "uint32":
    for v in values:
      result += adf_profile.create_u32(v)
  if data_format == "float32":
    for v in values:
      result += adf_profile.create_f32(v)
  if data_format == "classes":
    # class arrays are a list of uint08 padded to a multiple of 4 bytes
    result = create_bytearray(values, "uint08")
    padding = (4 - len(result) % 4) % 4
    result += b'\x00' * padding
  if data_format == "string":
    for v in values:
      if isinstance(v, str):
        v = v.encode("utf-8")
      # strings must be padded to a multiple of 8 bytes and end in a null character
      v += b'\00'
      padding = (8 - len(v) % 8) % 8
      result += v + (b'\x00' * padding)
  if data_format == "cell_definition":
    for v in values:
      result += adf_profile.create_u16(v.value["Type"].value)
      result += adf_profile.create_u16(0)
      result += adf_profile.create_u32(v.value["DataIndex"].value)
      result += adf_profile.create_u32(v.value["AttributeIndex"].value)
  return result

def update_non_instance_offsets(extracted_adf: Adf, added_size: int) -> list[dict]:
  updates = []
  logger.debug(f"  Updating file header offsets by {added_size}")
  offsets_and_values = [
    (extracted_adf.header_profile["instance_offset_offset"], extracted_adf.instance_offset),
    (extracted_adf.header_profile["typedef_offset_offset"], extracted_adf.typedef_offset),
    (extracted_adf.header_profile["stringhash_offset_offset"], extracted_adf.stringhash_offset),
    (extracted_adf.header_profile["nametable_offset_offset"], extracted_adf.nametable_offset),
    (extracted_adf.header_profile["total_size_offset"], extracted_adf.total_size),
    (extracted_adf.table_instance[0].header_profile["size_offset"], extracted_adf.table_instance[0].size),
  ]

  # Add offsets and values to updates list
  for offset, value in offsets_and_values:
    if value > 0:  # do not add to offsets of 0
      new_value = max(value + added_size, 0)
      updates.append({"offset": offset, "value": new_value})

  # Update values in the extractd ADF
  extracted_adf.instance_offset += added_size
  extracted_adf.typedef_offset += added_size
  if extracted_adf.stringhash_offset:  # ADF that extracts to XLSX don't have `stringhash_offset`
    extracted_adf.stringhash_offset += added_size
  extracted_adf.nametable_offset += added_size
  extracted_adf.total_size += added_size
  extracted_adf.table_instance[0].size += added_size
  # Update offsets in header_profile
  for k, v in extracted_adf.table_instance[0].header_profile.items():
    extracted_adf.table_instance[0].header_profile[k] = v + added_size

  return updates

def insert_bytearray(fp: io.BufferedRandom, update: dict) -> None:
  # Read data after the section to delete
  bytes_to_delete = update.get("bytes_to_remove", 0)
  fp.seek(update["offset"] + bytes_to_delete)
  remaining_data = fp.read()
  # Write new data at the original offset
  fp.seek(update["offset"])
  fp.write(update["value"])
  # Write back the remaining data and truncate to remove extra bytes if the new array is smaller
  fp.write(remaining_data)
  fp.truncate()