using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class SFXPlayer : IgnoreTime
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_fadeOutMusic_00241278 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal float _0024timer_00241279;

			internal SFXPlayer _0024self__00241280;

			public _0024(SFXPlayer self_)
			{
				_0024self__00241280 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241280.musicSource.clip != null)
					{
						_0024timer_00241279 = 1f;
						_0024self__00241280.resetRealTimeDelta();
						goto case 2;
					}
					goto IL_00b6;
				case 2:
					if (_0024timer_00241279 >= 0f)
					{
						_0024timer_00241279 = 1f - _0024self__00241280.realTimeDelta;
						_0024self__00241280.musicSource.volume = Mathf.Lerp(0f, _0024self__00241280.currentVolume(), _0024timer_00241279);
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					_0024self__00241280.musicSource.clip = null;
					goto IL_00b6;
				case 1:
					{
						result = 0;
						break;
					}
					IL_00b6:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal SFXPlayer _0024self__00241281;

		public _0024_fadeOutMusic_00241278(SFXPlayer self_)
		{
			_0024self__00241281 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00241281);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_fadeInMusic_00241282 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal float _0024timer_00241283;

			internal AudioClip _0024clip_00241284;

			internal SFXPlayer _0024self__00241285;

			public _0024(AudioClip clip, SFXPlayer self_)
			{
				_0024clip_00241284 = clip;
				_0024self__00241285 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024clip_00241284 != null)
					{
						PlayMusic(_0024clip_00241284, save: true);
					}
					if (_0024self__00241285.musicSource.clip != null)
					{
						_0024timer_00241283 = 0f;
						_0024self__00241285.resetRealTimeDelta();
						goto case 2;
					}
					goto IL_00bc;
				case 2:
					if (_0024timer_00241283 <= 1f)
					{
						_0024timer_00241283 = _0024self__00241285.realTimeDelta;
						_0024self__00241285.musicSource.volume = Mathf.Lerp(0f, _0024self__00241285.currentVolume(), _0024timer_00241283);
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					goto IL_00bc;
				case 1:
					{
						result = 0;
						break;
					}
					IL_00bc:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal AudioClip _0024clip_00241286;

		internal SFXPlayer _0024self__00241287;

		public _0024_fadeInMusic_00241282(AudioClip clip, SFXPlayer self_)
		{
			_0024clip_00241286 = clip;
			_0024self__00241287 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024clip_00241286, _0024self__00241287);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024fadeInOnMenu_00241288 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal SFXPlayer _0024self__00241289;

			public _0024(SFXPlayer self_)
			{
				_0024self__00241289 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, _0024self__00241289.StartCoroutine_Auto(_0024self__00241289.WaitForSecondsIgnore(5f))) ? 1 : 0);
					break;
				case 2:
					instance.fadeInMusic(_0024self__00241289.menu);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal SFXPlayer _0024self__00241290;

		public _0024fadeInOnMenu_00241288(SFXPlayer self_)
		{
			_0024self__00241290 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024self__00241290);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024play2MusicYield_00241291 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal float _0024time_00241292;

			internal SFXPlayer _0024self__00241293;

			public _0024(float time, SFXPlayer self_)
			{
				_0024time_00241292 = time;
				_0024self__00241293 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, _0024self__00241293.StartCoroutine_Auto(_0024self__00241293.WaitForSecondsIgnore(_0024time_00241292))) ? 1 : 0);
					break;
				case 2:
					_0024self__00241293.fadeInOnLoad();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal float _0024time_00241294;

		internal SFXPlayer _0024self__00241295;

		public _0024play2MusicYield_00241291(float time, SFXPlayer self_)
		{
			_0024time_00241294 = time;
			_0024self__00241295 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024time_00241294, _0024self__00241295);
		}
	}

	public AudioSource musicSource;

	public AudioClip onPause;

	public AudioClip loader;

	public AudioClip menu;

	private AudioClip lastMusic;

	[NonSerialized]
	public static SFXPlayer instance;

	public virtual void Awake()
	{
		instance = this;
	}

	public virtual float currentVolume()
	{
		return PlayerPrefsExt.GetFloat("Application.prefs.musicVolume", 1f);
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLoadMenuAfterLast += OnMenu;
		GlobalEventsExt.OnLoadBegin += OnLoadBegin;
		GlobalEventsExt.OnSetKey += onPrefsUpdate;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLoadMenuAfterLast -= OnMenu;
		GlobalEventsExt.OnLoadBegin -= OnLoadBegin;
		GlobalEventsExt.OnSetKey -= onPrefsUpdate;
	}

	public virtual void fadeOutMusic()
	{
		StartCoroutine(_fadeOutMusic());
	}

	private IEnumerator _fadeOutMusic()
	{
		return new _0024_fadeOutMusic_00241278(this).GetEnumerator();
	}

	public virtual void fadeInMusic()
	{
		fadeInMusic(null);
	}

	public virtual void fadeInMusic(AudioClip clip)
	{
		StartCoroutine(_fadeInMusic(clip));
	}

	private IEnumerator _fadeInMusic(AudioClip clip)
	{
		return new _0024_fadeInMusic_00241282(clip, this).GetEnumerator();
	}

	private void onPrefsUpdate()
	{
		musicSource.volume = currentVolume();
	}

	public virtual void OnMenu()
	{
		StartCoroutine(fadeInOnMenu());
	}

	private IEnumerator fadeInOnMenu()
	{
		return new _0024fadeInOnMenu_00241288(this).GetEnumerator();
	}

	public virtual void OnLoadBegin()
	{
		fadeInOnLoad();
	}

	private void fadeInOnLoad()
	{
		if (musicSource == null)
		{
			return;
		}
		MapItem mapInfo = Maps.getMapInfo(PlayerPrefsExt.GetInt("LastLevel", 0));
		if (!RuntimeServices.EqualityOperator(mapInfo, null) && !RuntimeServices.EqualityOperator(mapInfo.music, null))
		{
			int num = UnityEngine.Random.Range(0, mapInfo.music.Length);
			AudioClip audioClip = Resources.Load(mapInfo.music[num]) as AudioClip;
			if (audioClip != null)
			{
				instance.fadeInMusic(audioClip);
			}
		}
	}

	private void play2Music(AudioClip clip, float time)
	{
		PlayMusic(clip, save: false);
		StartCoroutine(play2MusicYield(time));
	}

	private IEnumerator play2MusicYield(float time)
	{
		return new _0024play2MusicYield_00241291(time, this).GetEnumerator();
	}

	public static void StopMusic()
	{
		instance.fadeOutMusic();
	}

	public static void PlayMusic(AudioClip clip, float time)
	{
		instance.play2Music(clip, time);
	}

	public static void PlayMusic(AudioClip clip)
	{
		instance.fadeInMusic();
	}

	public static void PlayLast()
	{
		PlayMusic(instance.lastMusic, save: false);
	}

	public static void PlayMusic(AudioClip clip, bool save)
	{
		SFXPlayer sFXPlayer = instance;
		if (!(sFXPlayer.musicSource == null) && !(clip == null))
		{
			sFXPlayer.musicSource.volume = 0f;
			sFXPlayer.musicSource.clip = clip;
			sFXPlayer.musicSource.Play(0uL);
			sFXPlayer.musicSource.volume = sFXPlayer.currentVolume();
			if (save)
			{
				sFXPlayer.lastMusic = clip;
			}
		}
	}
}
