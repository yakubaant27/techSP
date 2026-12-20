from google.protobuf import descriptor as _descriptor
from google.protobuf import descriptor_pool as _descriptor_pool
from google.protobuf import runtime_version as _runtime_version
from google.protobuf import symbol_database as _symbol_database
from google.protobuf.internal import builder as _builder
_runtime_version.ValidateProtobufRuntimeVersion(
    _runtime_version.Domain.PUBLIC,
    6,
    31,
    1,
    '',
    'recommendations.proto'
)

_sym_db = _symbol_database.Default()


DESCRIPTOR = _descriptor_pool.Default().AddSerializedFile(b'\n\x15recommendations.proto\x12\x1b\x62\x61ndwave.recommendations.v1\"E\n\rGenreAffinity\x12\x10\n\x08genre_id\x18\x01 \x01(\x03\x12\x12\n\ngenre_name\x18\x02 \x01(\t\x12\x0e\n\x06weight\x18\x03 \x01(\x01\"]\n\x0e\x43\x61ndidateTrack\x12\x10\n\x08track_id\x18\x01 \x01(\x03\x12\x11\n\tgenre_ids\x18\x02 \x03(\x03\x12\x12\n\nplay_count\x18\x03 \x01(\x03\x12\x12\n\nlike_count\x18\x04 \x01(\x03\"\xe9\x01\n\x15RecommendationRequest\x12\x0f\n\x07user_id\x18\x01 \x01(\x03\x12?\n\x0bpreferences\x18\x02 \x03(\x0b\x32*.bandwave.recommendations.v1.GenreAffinity\x12?\n\ncandidates\x18\x03 \x03(\x0b\x32+.bandwave.recommendations.v1.CandidateTrack\x12\x1a\n\x12\x65xcluded_track_ids\x18\x04 \x03(\x03\x12\r\n\x05limit\x18\x05 \x01(\x05\x12\x12\n\nrequest_id\x18\x06 \x01(\t\"C\n\x10RecommendedTrack\x12\x10\n\x08track_id\x18\x01 \x01(\x03\x12\r\n\x05score\x18\x02 \x01(\x01\x12\x0e\n\x06reason\x18\x03 \x01(\t\"W\n\x16RecommendationResponse\x12=\n\x06tracks\x18\x01 \x03(\x0b\x32-.bandwave.recommendations.v1.RecommendedTrack2\x8d\x01\n\x15RecommendationService\x12t\n\tRecommend\x12\x32.bandwave.recommendations.v1.RecommendationRequest\x1a\x33.bandwave.recommendations.v1.RecommendationResponseb\x06proto3')

_globals = globals()
_builder.BuildMessageAndEnumDescriptors(DESCRIPTOR, _globals)
_builder.BuildTopDescriptorsAndMessages(DESCRIPTOR, 'recommendations_pb2', _globals)
if not _descriptor._USE_C_DESCRIPTORS:
  DESCRIPTOR._loaded_options = None
  _globals['_GENREAFFINITY']._serialized_start=54
  _globals['_GENREAFFINITY']._serialized_end=123
  _globals['_CANDIDATETRACK']._serialized_start=125
  _globals['_CANDIDATETRACK']._serialized_end=218
  _globals['_RECOMMENDATIONREQUEST']._serialized_start=221
  _globals['_RECOMMENDATIONREQUEST']._serialized_end=454
  _globals['_RECOMMENDEDTRACK']._serialized_start=456
  _globals['_RECOMMENDEDTRACK']._serialized_end=523
  _globals['_RECOMMENDATIONRESPONSE']._serialized_start=525
  _globals['_RECOMMENDATIONRESPONSE']._serialized_end=612
  _globals['_RECOMMENDATIONSERVICE']._serialized_start=615
  _globals['_RECOMMENDATIONSERVICE']._serialized_end=756
