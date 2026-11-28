using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class BuildingPlace : NS
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024onDestroyYield_00241473 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal BuildingPlace _0024self__00241474;

			public _0024(BuildingPlace self_)
			{
				_0024self__00241474 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241474.builded = true;
					result = (Yield(2, new WaitForSeconds(10f)) ? 1 : 0);
					break;
				case 2:
					_0024self__00241474.builded = false;
					_0024self__00241474.updatePoint();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal BuildingPlace _0024self__00241475;

		public _0024onDestroyYield_00241473(BuildingPlace self_)
		{
			_0024self__00241475 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241475);
		}
	}

	public int playerIdCanCatch;

	public bool buildOnlyOnce;

	public int buildCount;

	public TurretBuilding turretBuilding;

	public int _playerId;

	public ComputerBotMain computerBotMain;

	public VillageMain villageMain;

	public Transform placeButton;

	public bool builded;

	public bool catching;

	private int startCatchId;

	public BuildOnStart buildOnStart;

	public override int playerId
	{
		get
		{
			return _playerId;
		}
		set
		{
			_playerId = value;
			updatePoint();
		}
	}

	public virtual void OnEnable()
	{
		transform.localScale = Vector3.one;
		GlobalEventsExt.OnLoad += OnLoad;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLoad -= OnLoad;
	}

	public virtual void Start()
	{
		if (buildOnStart == null)
		{
			buildOnStart = ((BuildOnStart)GetComponent(typeof(BuildOnStart))) as BuildOnStart;
		}
		if (Application.isPlaying)
		{
			float y = transform.position.y + 0.1f;
			Vector3 position = transform.position;
			float num = (position.y = y);
			Vector3 vector = (transform.position = position);
		}
	}

	public virtual void OnLoad()
	{
		hide();
	}

	public virtual bool canBuild(int playerId)
	{
		return (!buildOnlyOnce || buildCount <= 0) && canCatch(playerId) && ((!builded && playerId == villageMain.playerId && !catching && (villageMain.linker == null || ((bool)villageMain.linker && villageMain.linker.isProgressClearFor(villageMain.playerId)))) ? true : false);
	}

	public virtual bool canCatch(int playerId)
	{
		return (playerIdCanCatch == 0 || playerId == playerIdCanCatch) ? true : false;
	}

	public virtual void showTurretWindow(GameObject @object)
	{
		PlayerMain main = Players.getMain(playerId);
		StartCoroutine_Auto(main.showTurretWindow(this));
	}

	public virtual void onStartBuild(int playerId)
	{
		builded = true;
		updatePoint();
	}

	public virtual void onBuild(int playerId)
	{
		builded = true;
		buildCount++;
	}

	public virtual void onStartCatch(int playerId)
	{
		catching = true;
		startCatchId = playerId;
		updatePoint();
	}

	public virtual void onCatch(int playerId)
	{
		this.playerId = playerId;
		catching = false;
		if (buildOnStart != null)
		{
			buildOnStart.onCatch(playerId);
		}
	}

	public virtual void onEndCatch(int playerId)
	{
		catching = false;
		updatePoint();
	}

	public virtual void onStartDestroy(int playerId)
	{
	}

	public virtual void onDestroy()
	{
		PlayerMain main = Players.getMain(playerId);
		if (main != null)
		{
			main.hideTurretWindow();
		}
		StartCoroutine_Auto(onDestroyYield());
	}

	public virtual IEnumerator onDestroyYield()
	{
		return new _0024onDestroyYield_00241473(this).GetEnumerator();
	}

	private void updatePoint()
	{
		if (App.isMe(playerId) && !builded && (villageMain.linker == null || ((bool)villageMain.linker && villageMain.linker.isProgressClearFor(playerId))))
		{
			if (canCatch(playerId) && canBuild(playerId))
			{
				show();
			}
			return;
		}
		PlayerMain main = Players.getMain(playerId);
		if (main != null)
		{
			main.hideTurretWindow(this);
		}
		hide();
	}

	private void show()
	{
		placeButton.gameObject.SetActive(value: true);
	}

	private void hide()
	{
		placeButton.gameObject.SetActive(value: false);
	}

	public virtual void Main()
	{
	}
}
