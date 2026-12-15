import copy

import pytest

from holoclient import HolodexParseError, Stream, parse_video


def test_parse_video_returns_stream(raw_videos):
    s = parse_video(raw_videos[0])
    assert isinstance(s, Stream)
    assert s.id == "63h6iWhV1aM"
    assert s.channel_name == "Usada Pekora"
    assert s.duration == 62


def test_datetimes_are_timezone_aware(raw_videos):
    s = parse_video(raw_videos[1])
    assert s.start_actual is not None
    assert s.start_actual.utcoffset() is not None


def test_falls_back_to_name_when_english_name_is_null(raw_videos):
    assert parse_video(raw_videos[1]).channel_name == "Pekora Ch. 兎田ぺこら"


def test_optional_fields_default_to_none(raw_videos):
    s = parse_video(raw_videos[2])
    assert s.topic_id is None
    assert s.start_actual is None


def test_stream_is_frozen(raw_videos):
    s = parse_video(raw_videos[0])
    with pytest.raises(AttributeError):
        s.title = "changed"  # type: ignore[misc]


@pytest.mark.parametrize("field", ["id", "title", "type", "status", "channel"])
def test_missing_required_field_raises(raw_videos, field):
    raw = copy.deepcopy(raw_videos[0])  # never mutate a shared fixture
    del raw[field]
    with pytest.raises(HolodexParseError, match=field):
        parse_video(raw)


def test_bad_channel_raises_parse_error_with_cause(raw_videos):
    raw = copy.deepcopy(raw_videos[0])
    raw["channel"] = None
    with pytest.raises(HolodexParseError) as exc_info:
        parse_video(raw)
    assert isinstance(exc_info.value.__cause__, TypeError)


#def test_is_collab(streams):
#    assert [s.is_collab for s in streams[:3]] == [False, True, False]
