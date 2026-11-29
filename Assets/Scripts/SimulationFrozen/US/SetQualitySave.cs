using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using CompilerGenerated;
using UnityEngine;

[Serializable]
public class SetQualitySave : IgnoreTime
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024setValueQuality_00241861 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal int _0024currentIteration_00241862;

			internal int _0024index_00241863;

			internal float _0024value_00241864;

			internal SetQualitySave _0024self__00241865;

			public _0024(float value, SetQualitySave self_)
			{
				_0024value_00241864 = value;
				_0024self__00241865 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241865.iterationQuality++;
					_0024currentIteration_00241862 = _0024self__00241865.iterationQuality;
					result = (Yield(2, _0024self__00241865.StartCoroutine_Auto(_0024self__00241865.WaitForSecondsIgnore(0.5f))) ? 1 : 0);
					break;
				case 2:
					if (_0024self__00241865.iterationQuality != _0024currentIteration_00241862 || _0024self__00241865.inProgress)
					{
						goto case 1;
					}
					_0024self__00241865.inProgress = true;
					_0024index_00241863 = Mathf.RoundToInt(_0024value_00241864 * 3f);
					if (_0024index_00241863 != QualitySettings.GetQualityLevel())
					{
						if (_0024self__00241865.waitWin != null)
						{
							_0024self__00241865.waitWin.destroy();
						}
						_0024self__00241865.waitWin = Windows.createWindow(Windows.Type.Waiting, new object[0]);
						_0024self__00241865.waitWin.lockBackground();
						_0024self__00241865.waitWin.setBackgroundInactive();
						_0024self__00241865.waitWin.OnHided = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(_0024self__00241865.waitWin.destroy));
						_0024self__00241865.waitWin.show(1f);
						_0024self__00241865.lastTimeScale = Time.timeScale;
						Transition.play(TransitionStyle.Fade, 1f, autoDestruct: true);
						result = (Yield(3, _0024self__00241865.StartCoroutine_Auto(_0024self__00241865.WaitForSecondsIgnore(0.5f))) ? 1 : 0);
						break;
					}
					goto IL_01ea;
				case 3:
					result = (Yield(4, _0024self__00241865.StartCoroutine_Auto(_0024self__00241865.WaitForSecondsIgnore(0.5f))) ? 1 : 0);
					break;
				case 4:
					Time.timeScale = _0024self__00241865.lastTimeScale;
					goto IL_01ea;
				case 1:
					{
						result = 0;
						break;
					}
					IL_01ea:
					_0024self__00241865.inProgress = false;
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal float _0024value_00241866;

		internal SetQualitySave _0024self__00241867;

		public _0024setValueQuality_00241861(float value, SetQualitySave self_)
		{
			_0024value_00241866 = value;
			_0024self__00241867 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024value_00241866, _0024self__00241867);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024setValue_00241868 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal int _0024currentIteration_00241869;

			internal int _0024w_00241870;

			internal int _0024h_00241871;

			internal SetQualitySave _0024self__00241872;

			public _0024(SetQualitySave self_)
			{
				_0024self__00241872 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241872.slider == null)
					{
						goto case 1;
					}
					_0024self__00241872.iteration++;
					_0024currentIteration_00241869 = _0024self__00241872.iteration;
					result = (Yield(2, _0024self__00241872.StartCoroutine_Auto(_0024self__00241872.WaitForSecondsIgnore(0.5f))) ? 1 : 0);
					break;
				case 2:
					if (_0024self__00241872.iteration != _0024currentIteration_00241869 || _0024self__00241872.inProgress)
					{
						goto case 1;
					}
					_0024self__00241872.inProgress = true;
					_0024w_00241870 = 0;
					_0024h_00241871 = 0;
					if (SetQuality.instance.bestQuality.width > ResolutionsExt.minWidth)
					{
						_0024w_00241870 = Mathf.RoundToInt(Mathf.Lerp(ResolutionsExt.minWidth, SetQuality.instance.bestQuality.width, _0024self__00241872.slider.sliderValue));
						_0024h_00241871 = ResolutionsExt.GetHeight(_0024w_00241870, SetQuality.instance.bestQuality.width, SetQuality.instance.bestQuality.height);
						if (_0024w_00241870 != Screen.currentResolution.width)
						{
							if (_0024self__00241872.waitWin != null)
							{
								_0024self__00241872.waitWin.destroy();
							}
							_0024self__00241872.waitWin = Windows.createWindow(Windows.Type.Waiting, new object[0]);
							_0024self__00241872.waitWin.lockBackground();
							_0024self__00241872.waitWin.setBackgroundInactive();
							_0024self__00241872.waitWin.OnHided = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(_0024self__00241872.waitWin.destroy));
							_0024self__00241872.waitWin.show(1f);
							_0024self__00241872.lastTimeScale = Time.timeScale;
							Transition.play(TransitionStyle.Fade, 1f, autoDestruct: true);
							result = (Yield(3, _0024self__00241872.StartCoroutine_Auto(_0024self__00241872.WaitForSecondsIgnore(0.5f))) ? 1 : 0);
							break;
						}
					}
					goto IL_0297;
				case 3:
					Screen.SetResolution(_0024w_00241870, _0024h_00241871, fullscreen: true);
					result = (Yield(4, _0024self__00241872.StartCoroutine_Auto(_0024self__00241872.WaitForSecondsIgnore(0.5f))) ? 1 : 0);
					break;
				case 4:
					Time.timeScale = _0024self__00241872.lastTimeScale;
					goto IL_0297;
				case 1:
					{
						result = 0;
						break;
					}
					IL_0297:
					_0024self__00241872.inProgress = false;
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal SetQualitySave _0024self__00241873;

		public _0024setValue_00241868(SetQualitySave self_)
		{
			_0024self__00241873 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024self__00241873);
		}
	}

	public UILabel recommended;

	public Color recommendedColorOK;

	public Color recommendedColorDown;

	public Color recommendedColorUp;

	public string key;

	public UISlider slider;

	public UISlider sliderQuality;

	private Window waitWin;

	private int iteration;

	private int iterationQuality;

	private bool inProgress;

	private float lastTimeScale;

	private int lastIndex;

	public virtual void Start()
	{
		load();
	}

	public virtual void OnEnable()
	{
		if (inProgress)
		{
			Time.timeScale = lastTimeScale;
			inProgress = false;
		}
	}

	public virtual void OnLocalize(Localization loc)
	{
		updateRecommended();
	}

	public virtual void Update()
	{
		updateRecommended();
	}

	public virtual void saveQuality(float value)
	{
		StartCoroutine_Auto(setValueQuality(value));
	}

	private IEnumerator setValueQuality(float value)
	{
		return new _0024setValueQuality_00241861(value, this).GetEnumerator();
	}

	public virtual void save()
	{
		if (!(slider == null))
		{
			StartCoroutine_Auto(setValue());
		}
	}

	private IEnumerator setValue()
	{
		return new _0024setValue_00241868(this).GetEnumerator();
	}

	private void updateRecommended()
	{
		if (slider == null)
		{
			return;
		}
		int num = (int)FPS.getValue();
		switch (num)
		{
		case 0:
			lastIndex = 0;
			recommended.text = string.Empty;
			return;
		case 25:
		case 26:
		case 27:
		case 28:
		case 29:
		case 30:
		case 31:
		case 32:
		case 33:
		case 34:
		case 35:
			if (lastIndex != 1)
			{
				lastIndex = 1;
				recommended.text = Localization.instance.Get("Settings6RecommendedOk");
				(recommended as UIWidget).color = recommendedColorOK;
			}
			return;
		}
		if ((num >= 22 || num <= 38) && lastIndex == 1)
		{
			return;
		}
		if (num <= 25)
		{
			if (lastIndex != 2)
			{
				lastIndex = 2;
				if (slider.sliderValue == 0f)
				{
					recommended.text = string.Empty;
					return;
				}
				recommended.text = Localization.instance.Get("Settings6RecommendedDown");
				(recommended as UIWidget).color = recommendedColorDown;
			}
		}
		else if (lastIndex != 3)
		{
			lastIndex = 3;
			if (slider.sliderValue == 1f)
			{
				recommended.text = string.Empty;
				return;
			}
			recommended.text = Localization.instance.Get("Settings6RecommendedUp");
			(recommended as UIWidget).color = recommendedColorUp;
		}
	}

	public virtual void load()
	{
		if (!(slider == null))
		{
			float sliderValue = ((float)(Screen.currentResolution.width - ResolutionsExt.minWidth) + 0f) / ((float)(SetQuality.instance.bestQuality.width - ResolutionsExt.minWidth) + 0f);
			slider.sliderValue = sliderValue;
			if (!(sliderQuality == null))
			{
				int qualityLevel = QualitySettings.GetQualityLevel();
				sliderValue = ((qualityLevel != 0) ? (3f / (float)qualityLevel) : 0f);
				sliderQuality.sliderValue = sliderValue;
			}
		}
	}
}
