using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class UIObjectFromPrefs : UIPrefs
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024replaceObject_00241899 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal int _0024curIteration_00241900;

			internal string _0024path_00241901;

			internal UIObjectFromPrefs _0024self__00241902;

			public _0024(string path, UIObjectFromPrefs self_)
			{
				_0024path_00241901 = path;
				_0024self__00241902 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (string.IsNullOrEmpty(_0024path_00241901))
					{
						goto case 1;
					}
					_0024self__00241902.iteration++;
					_0024curIteration_00241900 = _0024self__00241902.iteration;
					result = (Yield(2, new WaitForSeconds(_0024self__00241902.delay)) ? 1 : 0);
					break;
				case 2:
					if (_0024self__00241902.iteration == _0024curIteration_00241900)
					{
						_0024self__00241902.create(_0024path_00241901);
						YieldDefault(1);
					}
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal string _0024path_00241903;

		internal UIObjectFromPrefs _0024self__00241904;

		public _0024replaceObject_00241899(string path, UIObjectFromPrefs self_)
		{
			_0024path_00241903 = path;
			_0024self__00241904 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024path_00241903, _0024self__00241904);
		}
	}

	public string key;

	public float delay;

	private string lastPath;

	private Transform currentObject;

	private Transform tr;

	private int iteration;

	public virtual void Awake()
	{
		tr = transform;
	}

	protected override void OnPrefsUpdate()
	{
		string text = PlayerPrefsExt.GetString(key, string.Empty);
		if (!(lastPath == text))
		{
			lastPath = text;
			StartCoroutine_Auto(replaceObject(text));
		}
	}

	public override void UpdateHalf()
	{
		tr.Rotate(0f, 1f, 0f);
		if (currentObject == null)
		{
			create(lastPath);
		}
	}

	private IEnumerator replaceObject(string path)
	{
		return new _0024replaceObject_00241899(path, this).GetEnumerator();
	}

	private void create(string path)
	{
		if (string.IsNullOrEmpty(path))
		{
			return;
		}
		int i = 0;
		Component[] componentsInChildren = GetComponentsInChildren(typeof(Transform));
		for (int length = componentsInChildren.Length; i < length; i++)
		{
			if (((Transform)componentsInChildren[i]).parent == tr)
			{
				UnityEngine.Object.Destroy(((Transform)componentsInChildren[i]).gameObject);
			}
		}
		GameObject gameObject = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load(path) as GameObject, transform.position, transform.rotation)) as GameObject;
		gameObject.transform.parent = transform;
		int j = 0;
		Component[] componentsInChildren2 = gameObject.GetComponentsInChildren(typeof(ParticleSystem), includeInactive: true);
		for (int length2 = componentsInChildren2.Length; j < length2; j++)
		{
			((ParticleSystem)componentsInChildren2[j]).startSize = 0.1f;
			((ParticleSystem)componentsInChildren2[j]).startLifetime = 0.15f;
		}
		Misc.setLayers(gameObject, this.gameObject.layer);
		currentObject = gameObject.transform;
		currentObject.localPosition = Vector3.zero;
		currentObject.localScale = Vector3.one;
		UnitMain unitMain = ((UnitMain)currentObject.GetComponent(typeof(UnitMain))) as UnitMain;
		if (unitMain != null)
		{
			tr.localScale = Vector3.one * 30f;
			unitMain.setupMaterial(1);
			if (unitMain.bar != null)
			{
				UnityEngine.Object.Destroy(unitMain.bar.gameObject);
			}
			UnityEngine.Object.Destroy(unitMain);
		}
		unitMain = null;
		BuildingMain buildingMain = ((BuildingMain)currentObject.GetComponent(typeof(BuildingMain))) as BuildingMain;
		if (buildingMain != null)
		{
			tr.localScale = Vector3.one * 10f;
			UnityEngine.Object.Destroy(buildingMain);
		}
		buildingMain = null;
		gameObject = null;
	}
}
