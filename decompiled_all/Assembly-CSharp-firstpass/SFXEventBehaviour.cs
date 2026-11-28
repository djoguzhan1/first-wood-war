using System;
using System.Collections;
using UnityEngine;

public class SFXEventBehaviour : MonoBehaviourExt
{
	[Serializable]
	public class SoundList
	{
		public enum SoundFiles
		{
			MenuTopClick,
			MenuMainClick,
			MenuMapClick,
			MenuSwitchDifficulty,
			MenuBattleButton,
			MenuUnlockUnit,
			MenuSkillCompleted,
			MenuShopBuy,
			MenuSkillUp1,
			MenuSkillUp2,
			MenuSkillUp3,
			MenuSkillUp4,
			MenuSkillUp5,
			MenuSkillUp6,
			MenuSkillUp7,
			MenuSkillUp8,
			MenuSkillUp9,
			MenuSkillUp10,
			GameBuildUnit,
			GameUpgradeUnit,
			GameUpgradeTower,
			GameBuildTower,
			GameSellTower,
			GameVillageCatched,
			GameVillageUpgrade,
			GameTrebuchetReady,
			GameTrebuchetStartFire,
			GameTrebuchetFly,
			GameTrebuchetDestroy,
			GameCastleUnitIn,
			GameCastleEnemyIn,
			GameWin,
			GameDefeat,
			UnitAttackWorker,
			UnitAttackWood,
			UnitAttackMetal,
			UnitAttackSlingshot,
			UnitAttackBow,
			UnitAttackArbalet,
			UnitAttackGun,
			UnitAttackTurret,
			UnitAttackSaber,
			UnitAttackMetalNeck,
			UnitAttackFire,
			UnitAttackMagic,
			UnitAttackCapture,
			UnitAttackIce,
			UnitAttackBox,
			UnitDie,
			MenuUnitUpgradeSelect,
			GameAchievementMake,
			UnitAttackMushroom,
			UnitAttackSaber1,
			UnitAttackSaber2,
			UnitAttackSaber3,
			UnitAttackSaber4,
			UnitAttackGun1,
			UnitAttackWorker1,
			UnitAttackWorker2,
			UnitAttackWorker3,
			UnitAttackWood1,
			UnitAttackWood2,
			UnitAttackMetal1,
			UnitAttackMetal2,
			UnitAttackMetal3,
			UnitAttackMetal4,
			TowerAttackFire,
			UnitSpawnCommon,
			UnitSpawnCommon1,
			UnitSpawnCommon2,
			UnitSpawnCommon3,
			UnitSpawnCommon4,
			UnitSpawnCommon5,
			UnitSpawnCommon6,
			UnitSpawnCommon7,
			UnitSpawnCommon8,
			UnitSpawnCommon9,
			UnitSpawnCommon10,
			UnitSpawnCommon11,
			UnitSpawnArcher,
			UnitSpawnArcher1,
			UnitSpawnArcher2,
			UnitSpawnArcher3,
			UnitSpawnArcher4,
			UnitSpawnArcher5,
			UnitSpawnArcher6,
			UnitSpawnMagic,
			UnitSpawnMagic1,
			UnitSpawnMagic2,
			UnitSpawnMagic3,
			UnitSpawnNinja,
			UnitSpawnNinja1,
			UnitSpawnNinja2,
			UnitSpawnNinja3,
			UnitSpawnNinja4,
			UnitSpawnNinja5,
			UnitSpawnNinja6,
			GameDefeat1,
			GameDefeat2,
			GameDefeat3,
			GameDefeat4,
			GameDefeat5,
			GameDefeat6,
			GameDefeat7,
			AxeAttack1,
			AxeAttack2,
			AxeAttack3,
			AxeAttack4,
			Birds1,
			Birds2,
			Birds3,
			BowAttack1,
			BowAttack2,
			BowAttack3,
			BowAttack4,
			BuildGate1,
			BuyMoney1,
			BuyMoney2,
			BuyNuts1,
			BuyNuts2,
			BuyNuts3,
			CannonAttack1,
			CannonAttack2,
			CapturePoint1,
			CrashGate1,
			Crickets1,
			Crickets2,
			CrossbowAttack1,
			CrossbowAttack2,
			CrossbowAttack3,
			CrossbowAttack4,
			CudgelAttack1,
			CudgelAttack2,
			CudgelAttack3,
			CudgelAttack4,
			Dead1,
			Dead2,
			Dead3,
			Dead4,
			FellerWork1,
			FellerWork2,
			FellerWork3,
			FireballAttack1,
			FireballAttack2,
			FireballAttack3,
			FireballAttack4,
			FlamethrowerAttack1,
			FlamethrowerAttack2,
			FlamethrowerAttack3,
			FlamethrowerAttack4,
			GiantAttack1,
			GiantAttack2,
			GunAttack1,
			GunAttack2,
			GunAttack3,
			GunAttack4,
			SawmillWork1,
			SlingshotAttack1,
			SlingshotAttack2,
			SlingshotAttack3,
			SlingshotAttack4,
			TrebuchetAttack1,
			TrebuchetBoom1,
			Wind1,
			SwordAttack1,
			SwordAttack2,
			SwordAttack3,
			SwordAttack4,
			MushroomAttack1,
			MagicAttack1,
			CaptureAttack1,
			CastleExplosion
		}

		public enum Ambience
		{
			MainCamera,
			CurrentObject
		}

		public float delayFromStart;

		public SoundFiles sound;

		public Ambience ambience;

		[SerializeField]
		public float volume = 1f;

		[SerializeField]
		public float pan = 1f;

		private AudioSource sourceObject;

		private AudioClip sourceCached;

		private string sourceCachedString = string.Empty;

		private AudioClip source
		{
			get
			{
				if (sourceCached == null || sourceCachedString != sound.ToString())
				{
					sourceCached = ObjectCache.getCache("Data/Sfx/sounds/" + sound) as AudioClip;
					sourceCachedString = sound.ToString();
				}
				return sourceCached;
			}
		}

		private float systemVolume
		{
			get
			{
				string text = "Application.prefs.soundVolume";
				return PlayerPrefs.GetFloat("SaveLoad.currentSlot." + PlayerPrefs.GetInt("SaveLoad.currentSlot", 0) + text, 0f);
			}
		}

		public void Init(AudioSource sourceObject)
		{
			sourceCached = source;
			this.sourceObject = sourceObject;
			if (this.sourceObject != null)
			{
				this.sourceObject.rolloffMode = AudioRolloffMode.Linear;
			}
		}

		public IEnumerator PlayWait(Style style, GameObject go)
		{
			yield return new WaitForSeconds(delayFromStart);
			Play(sound, style, go);
		}

		public void Play(Style style, GameObject go)
		{
			Play(sound, style, go);
		}

		public void Play(SoundFiles sound, Style style, GameObject go)
		{
			float num = volume * systemVolume;
			bool loop = false;
			if (style == Style.Loop)
			{
				loop = true;
			}
			this.sound = sound;
			if (!(source == null))
			{
				if (ambience == Ambience.MainCamera && SFXMain.instance != null)
				{
					SFXMain.instance.Play(source, num, loop);
				}
				if (ambience == Ambience.CurrentObject)
				{
					NGUITools.PlaySound(sourceObject, source, num, loop, pan);
				}
			}
		}
	}

	public enum Events
	{
		OnClick,
		OnStart,
		ManualEvent,
		OnEnable,
		OnDisable
	}

	public enum Style
	{
		OncePlayAll,
		Loop,
		OnceRandom
	}

	public void Init(SoundList[] playSounds)
	{
		if (playSounds != null && playSounds.Length != 0)
		{
			AudioSource sourceObject = null;
			SoundList soundList = playSounds[0];
			if (soundList != null && soundList.ambience == SoundList.Ambience.CurrentObject)
			{
				sourceObject = base.gameObject.AddComponent<AudioSource>();
			}
			foreach (SoundList soundList2 in playSounds)
			{
				soundList2.Init(sourceObject);
			}
		}
	}

	protected void PlaySound(SoundList[] sounds, Style style)
	{
		if ((style == Style.OncePlayAll || style == Style.Loop) && base.gameObject.activeInHierarchy)
		{
			foreach (SoundList soundList in sounds)
			{
				if (soundList.delayFromStart == 0f)
				{
					soundList.Play(style, base.gameObject);
				}
				else
				{
					StartCoroutine(soundList.PlayWait(style, base.gameObject));
				}
			}
		}
		if (style == Style.OnceRandom)
		{
			int num = UnityEngine.Random.Range(0, sounds.Length);
			if (sounds[num].delayFromStart == 0f)
			{
				sounds[num].Play(style, base.gameObject);
			}
			else
			{
				StartCoroutine(sounds[num].PlayWait(style, base.gameObject));
			}
		}
	}

	protected void PlaySound(SoundList sound, SoundList.SoundFiles soundFile, Style style)
	{
		if (style == Style.OncePlayAll || style == Style.Loop)
		{
			sound.Play(soundFile, style, base.gameObject);
		}
	}
}
