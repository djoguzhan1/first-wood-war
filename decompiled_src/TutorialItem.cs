using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class TutorialItem : IgnoreTime
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_show_00241390 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal Window _0024win_00241391;

			internal BuildingMain _0024bMain_00241392;

			internal GameObject _0024go_00241393;

			internal UIWidget _0024wig_00241394;

			internal Color _0024c_00241395;

			internal GameObject _0024tCast_00241396;

			internal Vector3 _0024pos_00241397;

			internal int _0024i_00241398;

			internal GameObject _0024foundGO_00241399;

			internal GameObject _0024centerOnTagGO_00241400;

			internal int _0024_0024284_00241401;

			internal GameObject[] _0024_0024285_00241402;

			internal int _0024_0024286_00241403;

			internal float _0024_0024901_00241404;

			internal Vector3 _0024_0024902_00241405;

			internal float _0024_0024903_00241406;

			internal Vector3 _0024_0024904_00241407;

			internal TutorialItem _0024self__00241408;

			public _0024(TutorialItem self_)
			{
				_0024self__00241408 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (Tutorial.instance == null)
					{
						goto case 1;
					}
					if (_0024self__00241408.speedX2)
					{
						Time.timeScale = 2f;
					}
					else
					{
						Time.timeScale = 1f;
					}
					UIButtonMessage.tutorialWaitForClickOn = null;
					_0024win_00241391 = Tutorial.mainWindow;
					if (_0024self__00241408.showBackground)
					{
						_0024win_00241391.showBackground();
					}
					else
					{
						_0024win_00241391.hideBackground();
					}
					if (_0024self__00241408.setSpecialMagicReady)
					{
						_0024bMain_00241392 = Players.getBuildingMain(1) as BuildingMain;
						_0024bMain_00241392.specialMagicReady[_0024self__00241408.specialMagicIndex] = true;
						_0024bMain_00241392.specialMagicUsed[_0024self__00241408.specialMagicIndex] = 0;
					}
					_0024win_00241391.show();
					if (_0024win_00241391.mainSprite != null && _0024self__00241408.enableObjects.Length > 0)
					{
						if (_0024self__00241408.enableObjects[0].transform.position.x <= _0024win_00241391.mainSprite.transform.position.x)
						{
							float num = (_0024_0024903_00241406 = 0f);
							Vector3 vector = (_0024_0024904_00241407 = _0024win_00241391.mainSprite.transform.localEulerAngles);
							float num2 = (_0024_0024904_00241407.y = _0024_0024903_00241406);
							Vector3 vector2 = (_0024win_00241391.mainSprite.transform.localEulerAngles = _0024_0024904_00241407);
						}
						else
						{
							float num3 = (_0024_0024901_00241404 = 180f);
							Vector3 vector4 = (_0024_0024902_00241405 = _0024win_00241391.mainSprite.transform.localEulerAngles);
							float num4 = (_0024_0024902_00241405.y = _0024_0024901_00241404);
							Vector3 vector5 = (_0024win_00241391.mainSprite.transform.localEulerAngles = _0024_0024902_00241405);
						}
					}
					if (_0024self__00241408.objectWithButton)
					{
						Tutorial.mainWindow.mainButton.gameObject.SetActive(value: true);
					}
					else
					{
						Tutorial.mainWindow.mainButton.gameObject.SetActive(value: false);
					}
					if (_0024self__00241408.objectWithCancelButton)
					{
						Tutorial.mainWindow.cancelButton.gameObject.SetActive(value: true);
					}
					else
					{
						Tutorial.mainWindow.cancelButton.gameObject.SetActive(value: false);
					}
					TweenPosition.Begin(_0024win_00241391.tweenObject.gameObject, 1f, new Vector3(_0024self__00241408.paddingX, 0f, 0f));
					_0024win_00241391.setText(Localization.instance.Get(_0024self__00241408.textKey));
					_0024_0024284_00241401 = 0;
					_0024_0024285_00241402 = _0024self__00241408.enableObjects;
					for (_0024_0024286_00241403 = _0024_0024285_00241402.Length; _0024_0024284_00241401 < _0024_0024286_00241403; _0024_0024284_00241401++)
					{
						if (_0024_0024285_00241402[_0024_0024284_00241401] != null)
						{
							_0024_0024285_00241402[_0024_0024284_00241401].SetActive(value: true);
							_0024wig_00241394 = ((UIWidget)_0024_0024285_00241402[_0024_0024284_00241401].GetComponent(typeof(UIWidget))) as UIWidget;
							if (_0024wig_00241394 != null)
							{
								_0024c_00241395 = Color.white;
								_0024c_00241395.a = 0f;
								_0024wig_00241394.color = _0024c_00241395;
								TweenColor.Begin(_0024wig_00241394.gameObject, 1f, Color.white);
							}
							_0024wig_00241394 = null;
						}
					}
					Trebuchet.addBullets(2, _0024self__00241408.setTrebuchetBulletsSlot2);
					Trebuchet.addBullets(3, _0024self__00241408.setTrebuchetBulletsSlot3);
					Tutorial.AddWood(_0024self__00241408.addWood);
					App.pauseCamera();
					App.godMode = _0024self__00241408.godMode;
					if (_0024self__00241408.castUnit)
					{
						_0024tCast_00241396 = GameObject.FindWithTag(_0024self__00241408.castTag);
						_0024pos_00241397 = _0024tCast_00241396.transform.position;
						for (_0024i_00241398 = 0; _0024i_00241398 < _0024self__00241408.unitsCount; _0024i_00241398++)
						{
							if (_0024self__00241408.castUnitPlayer == 1)
							{
								Tutorial.buildingMain.unitCast(_0024pos_00241397, _0024self__00241408.castObject);
							}
							else
							{
								ComputerBotMain.instance.buildingMain.unitCast(_0024pos_00241397, _0024self__00241408.castObject);
							}
						}
					}
					if (_0024self__00241408.waitForClickOnTag != string.Empty)
					{
						TutorialMessage.waitTargetCompleted = false;
						TutorialMessage.waitTargetTag = _0024self__00241408.waitForClickOnTag;
						_0024foundGO_00241399 = null;
						goto case 2;
					}
					goto IL_058f;
				case 2:
					if (_0024foundGO_00241399 == null)
					{
						_0024foundGO_00241399 = GameObject.FindWithTag(_0024self__00241408.waitForClickOnTag) as GameObject;
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					UIButtonMessage.tutorialWaitForClickOn = _0024foundGO_00241399;
					goto IL_058f;
				case 3:
					if (_0024centerOnTagGO_00241400 == null)
					{
						_0024centerOnTagGO_00241400 = GameObject.FindWithTag(_0024self__00241408.centerOnTag) as GameObject;
						result = (YieldDefault(3) ? 1 : 0);
						break;
					}
					goto IL_05ed;
				case 1:
					{
						result = 0;
						break;
					}
					IL_058f:
					_0024centerOnTagGO_00241400 = null;
					if (_0024self__00241408.centerOnTag != string.Empty)
					{
						goto case 3;
					}
					goto IL_05ed;
					IL_05ed:
					if (_0024self__00241408.setTrebuchetReady)
					{
						Tutorial.playerMain.trebuchetIconReloaded = false;
						Tutorial.playerMain.trebuchetIconValue = 0f;
					}
					if (_0024self__00241408.disableAllClicks)
					{
						TutorialMessage.waitTargetCompleted = false;
						TutorialMessage.waitTargetTag = "NoTag";
						UIButtonMessage.tutorialWaitForClickOn = _0024self__00241408.gameObject;
					}
					if (_0024self__00241408.videoView)
					{
						App.videoBuildingView();
					}
					else
					{
						App.normalView();
					}
					if (_0024self__00241408.objectIs3D)
					{
						if (_0024centerOnTagGO_00241400 != null)
						{
							App.setCameraViewTo(_0024centerOnTagGO_00241400.transform.position, imm: false);
						}
						else if (UIButtonMessage.tutorialWaitForClickOn != null)
						{
							App.setCameraViewTo(UIButtonMessage.tutorialWaitForClickOn.transform.position, imm: false);
						}
						else
						{
							App.setCameraViewTo(_0024self__00241408.transform.position, imm: false);
						}
					}
					App.pauseCamera();
					if (_0024self__00241408.hide3DBars)
					{
						App.barsPanel3D.gameObject.SetActive(value: false);
					}
					else
					{
						App.barsPanel3D.gameObject.SetActive(value: true);
					}
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal TutorialItem _0024self__00241409;

		public _0024_show_00241390(TutorialItem self_)
		{
			_0024self__00241409 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00241409);
		}
	}

	public int index;

	public string textKey;

	public float paddingX;

	public GameObject[] enableObjects;

	public bool speedX2;

	public bool objectIs3D;

	public string centerOnTag;

	public bool objectWithButton;

	public bool objectWithCancelButton;

	public bool showBackground;

	public string waitForClickOnTag;

	public bool hide3DBars;

	public bool videoView;

	public bool videoTagsVideo;

	public string followTag;

	public bool followObject;

	private GameObject followGO;

	public bool disableAllClicks;

	public int addWood;

	public bool castUnit;

	public App.GodMode godMode;

	public string castTag;

	public int castUnitPlayer;

	public int unitsCount;

	public StorageUnit castObject;

	public bool setTrebuchetReady;

	public int setTrebuchetBulletsSlot2;

	public int setTrebuchetBulletsSlot3;

	public bool setSpecialMagicReady;

	public int specialMagicIndex;

	private bool windowOpen;

	private bool windowTurretOpen;

	private bool turretBuilded;

	public float timeToOut;

	public int repeatTimes;

	private int repeatTimesCurrent;

	public TutorialItem()
	{
		textKey = string.Empty;
		centerOnTag = string.Empty;
		objectWithButton = true;
		showBackground = true;
		waitForClickOnTag = string.Empty;
		followTag = string.Empty;
		godMode = App.GodMode.None;
		castTag = string.Empty;
		castUnitPlayer = 1;
		unitsCount = 1;
		timeToOut = 1f;
	}

	public virtual void OnEnable()
	{
	}

	public virtual void OnDisable()
	{
	}

	public virtual void Init()
	{
		if (!(Tutorial.instance == null))
		{
			index = Tutorial.AllocateNewId();
		}
	}

	public virtual void OnClickWaitTarget()
	{
		TutorialMessage.waitTargetCompleted = false;
		repeatTimesCurrent++;
		if (repeatTimesCurrent >= repeatTimes)
		{
			waitForClickOnTag = string.Empty;
			Tutorial.ShowNextItem();
		}
		else
		{
			StartCoroutine_Auto(_show());
		}
	}

	public virtual void OnTrigger()
	{
		if (videoView && followObject)
		{
			videoView = false;
		}
		else
		{
			if (!videoTagsVideo)
			{
				return;
			}
			TutorialVideoViewItem.currentTag = string.Empty;
			videoTagsVideo = false;
		}
		Tutorial.ShowNextItem();
	}

	public virtual void Update()
	{
		if (Tutorial.instance == null || Tutorial.lastItem == null || Tutorial.lastItem.index != index)
		{
			return;
		}
		if (followObject)
		{
			if (followGO != null && !followGO.activeSelf)
			{
				followGO.tag = string.Empty;
				followGO = null;
			}
			if (followGO == null)
			{
				followGO = GameObject.FindWithTag(followTag);
			}
			else
			{
				App.setCameraViewTo(followGO.transform.position);
			}
		}
		if (waitForClickOnTag != string.Empty && waitForClickOnTag == TutorialMessage.waitTargetTag && TutorialMessage.waitTargetCompleted)
		{
			OnClickWaitTarget();
		}
	}

	public virtual void show()
	{
		StartCoroutine(_show());
	}

	private IEnumerator _show()
	{
		return new _0024_show_00241390(this).GetEnumerator();
	}

	public virtual void hide()
	{
		if (Tutorial.instance == null)
		{
			return;
		}
		int i = 0;
		GameObject[] array = enableObjects;
		for (int length = array.Length; i < length; i++)
		{
			if (array[i] != null)
			{
				UIWidget uIWidget = ((UIWidget)array[i].GetComponent(typeof(UIWidget))) as UIWidget;
				if (uIWidget != null)
				{
					Color white = Color.white;
					white.a = 0f;
					uIWidget.color = Color.white;
					TweenColor.Begin(uIWidget.gameObject, 1f, white);
				}
				array[i].SetActive(value: false);
			}
		}
	}
}
