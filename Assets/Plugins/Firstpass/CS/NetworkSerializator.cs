using System;
using System.Runtime.Serialization;
using UnityEngine;

public class NetworkSerializator
{
	[Serializable]
	public class SNetPlayer : ISerializable
	{
		public int id;

		public SNetPlayer()
		{
		}

		protected SNetPlayer(SerializationInfo info, StreamingContext context)
		{
			if (info == null)
			{
				throw new ArgumentNullException("info");
			}
			id = (int)info.GetValue("id", typeof(int));
		}

		public override string ToString()
		{
			return "SNetPlayer: " + id + string.Empty;
		}

		public virtual void GetObjectData(SerializationInfo info, StreamingContext context)
		{
			if (info == null)
			{
				throw new ArgumentNullException("info");
			}
			info.AddValue("id", id);
		}
	}

	[Serializable]
	public class SNetViewID : ISerializable
	{
		public int id;

		public int playerId;

		public SNetViewID()
		{
		}

		protected SNetViewID(SerializationInfo info, StreamingContext context)
		{
			if (info == null)
			{
				throw new ArgumentNullException("info");
			}
			id = (int)info.GetValue("id", typeof(int));
			playerId = (int)info.GetValue("playerId", typeof(int));
		}

		public override string ToString()
		{
			return "SNetViewID: " + id + "; " + playerId;
		}

		public virtual void GetObjectData(SerializationInfo info, StreamingContext context)
		{
			if (info == null)
			{
				throw new ArgumentNullException("info");
			}
			info.AddValue("id", id);
			info.AddValue("playerId", playerId);
		}
	}

	[Serializable]
	public class SVector2 : ISerializable
	{
		public float x;

		public float y;

		public SVector2(float x, float y)
		{
			this.x = x;
			this.y = y;
		}

		public SVector2()
		{
		}

		protected SVector2(SerializationInfo info, StreamingContext context)
		{
			if (info == null)
			{
				throw new ArgumentNullException("info");
			}
			x = (float)info.GetValue("x", typeof(float));
			y = (float)info.GetValue("y", typeof(float));
		}

		public override string ToString()
		{
			return "SVector2: " + x + "; " + y;
		}

		public virtual void GetObjectData(SerializationInfo info, StreamingContext context)
		{
			if (info == null)
			{
				throw new ArgumentNullException("info");
			}
			info.AddValue("x", x);
			info.AddValue("y", y);
		}
	}

	[Serializable]
	public class SVector3 : ISerializable
	{
		public float x;

		public float y;

		public float z;

		public SVector3(float x, float y, float z)
		{
			this.x = x;
			this.y = y;
			this.z = z;
		}

		public SVector3()
		{
		}

		protected SVector3(SerializationInfo info, StreamingContext context)
		{
			if (info == null)
			{
				throw new ArgumentNullException("info");
			}
			x = (float)info.GetValue("x", typeof(float));
			y = (float)info.GetValue("y", typeof(float));
			z = (float)info.GetValue("z", typeof(float));
		}

		public override string ToString()
		{
			return "SVector3: " + x + "; " + y + "; " + z;
		}

		public virtual void GetObjectData(SerializationInfo info, StreamingContext context)
		{
			if (info == null)
			{
				throw new ArgumentNullException("info");
			}
			info.AddValue("x", x);
			info.AddValue("y", y);
			info.AddValue("z", z);
		}
	}

	[Serializable]
	public class SVector4 : ISerializable
	{
		public float x;

		public float y;

		public float z;

		public float w;

		public SVector4(float x, float y, float z, float w)
		{
			this.x = x;
			this.y = y;
			this.z = z;
			this.w = w;
		}

		public SVector4()
		{
		}

		protected SVector4(SerializationInfo info, StreamingContext context)
		{
			if (info == null)
			{
				throw new ArgumentNullException("info");
			}
			x = (float)info.GetValue("x", typeof(float));
			y = (float)info.GetValue("y", typeof(float));
			z = (float)info.GetValue("z", typeof(float));
			w = (float)info.GetValue("w", typeof(float));
		}

		public override string ToString()
		{
			return "SVector4: " + x + "; " + y + "; " + z + "; " + w;
		}

		public virtual void GetObjectData(SerializationInfo info, StreamingContext context)
		{
			if (info == null)
			{
				throw new ArgumentNullException("info");
			}
			info.AddValue("x", x);
			info.AddValue("y", y);
			info.AddValue("z", z);
			info.AddValue("w", w);
		}
	}

	[Serializable]
	public class SQuaternion : ISerializable
	{
		public float x;

		public float y;

		public float z;

		public float w;

		public SQuaternion(float x, float y, float z, float w)
		{
			this.x = x;
			this.y = y;
			this.z = z;
			this.w = w;
		}

		public SQuaternion()
		{
		}

		protected SQuaternion(SerializationInfo info, StreamingContext context)
		{
			if (info == null)
			{
				throw new ArgumentNullException("info");
			}
			x = (float)info.GetValue("x", typeof(float));
			y = (float)info.GetValue("y", typeof(float));
			z = (float)info.GetValue("z", typeof(float));
			w = (float)info.GetValue("w", typeof(float));
		}

		public override string ToString()
		{
			return "SQuaternion: " + x + "; " + y + "; " + z + "; " + w;
		}

		public virtual void GetObjectData(SerializationInfo info, StreamingContext context)
		{
			if (info == null)
			{
				throw new ArgumentNullException("info");
			}
			info.AddValue("x", x);
			info.AddValue("y", y);
			info.AddValue("z", z);
			info.AddValue("w", w);
		}
	}

	[Serializable]
	public class SColor : ISerializable
	{
		public float a;

		public float r;

		public float g;

		public float b;

		public SColor(float r, float g, float b, float a)
		{
			this.a = a;
			this.r = r;
			this.g = g;
			this.b = b;
		}

		public SColor()
		{
		}

		protected SColor(SerializationInfo info, StreamingContext context)
		{
			if (info == null)
			{
				throw new ArgumentNullException("info");
			}
			a = (float)info.GetValue("a", typeof(float));
			r = (float)info.GetValue("r", typeof(float));
			g = (float)info.GetValue("g", typeof(float));
			b = (float)info.GetValue("b", typeof(float));
		}

		public override string ToString()
		{
			return "SColor: " + r + "; " + g + "; " + b + "; " + a;
		}

		public virtual void GetObjectData(SerializationInfo info, StreamingContext context)
		{
			if (info == null)
			{
				throw new ArgumentNullException("info");
			}
			info.AddValue("a", a);
			info.AddValue("r", r);
			info.AddValue("g", g);
			info.AddValue("b", b);
		}
	}

	public static SVector2 EncodeVector2(Vector2 inObject)
	{
		SVector2 sVector = new SVector2();
		sVector.x = inObject.x;
		sVector.y = inObject.y;
		return sVector;
	}

	public static SVector3 EncodeVector3(Vector3 inObject)
	{
		SVector3 sVector = new SVector3();
		sVector.x = inObject.x;
		sVector.y = inObject.y;
		sVector.z = inObject.z;
		return sVector;
	}

	public static SVector4 EncodeVector4(Vector4 inObject)
	{
		SVector4 sVector = new SVector4();
		sVector.x = inObject.x;
		sVector.y = inObject.y;
		sVector.z = inObject.z;
		sVector.w = inObject.w;
		return sVector;
	}

	public static SQuaternion EncodeQuaternion(Quaternion inObject)
	{
		SQuaternion sQuaternion = new SQuaternion();
		sQuaternion.x = inObject.x;
		sQuaternion.y = inObject.y;
		sQuaternion.z = inObject.z;
		sQuaternion.w = inObject.w;
		return sQuaternion;
	}

	public static SColor EncodeColor(Color inObject)
	{
		SColor sColor = new SColor();
		sColor.r = inObject.r;
		sColor.g = inObject.g;
		sColor.b = inObject.b;
		sColor.a = inObject.a;
		return sColor;
	}

	public static SNetViewID EncodeNetViewId(NetworkSolutionViewID inObject)
	{
		SNetViewID sNetViewID = new SNetViewID();
		sNetViewID.id = inObject.id;
		sNetViewID.playerId = inObject.player.id;
		return sNetViewID;
	}

	public static SNetPlayer EncodeNetPlayer(NetworkSolutionPlayer inObject)
	{
		SNetPlayer sNetPlayer = new SNetPlayer();
		sNetPlayer.id = inObject.id;
		return sNetPlayer;
	}

	public static Vector2 DecodeVector2(SVector2 inObject)
	{
		return new Vector2(inObject.x, inObject.y);
	}

	public static Vector3 DecodeVector3(SVector3 inObject)
	{
		return new Vector3(inObject.x, inObject.y, inObject.z);
	}

	public static Vector4 DecodeVector4(SVector4 inObject)
	{
		return new Vector4(inObject.x, inObject.y, inObject.z, inObject.w);
	}

	public static Quaternion DecodeQuaternion(SQuaternion inObject)
	{
		return new Quaternion(inObject.x, inObject.y, inObject.z, inObject.w);
	}

	public static Color DecodeColor(SColor inObject)
	{
		return new Color(inObject.r, inObject.g, inObject.b, inObject.a);
	}

	public static NetworkSolutionViewID DecodeNetViewId(SNetViewID inObject)
	{
		return new NetworkSolutionViewID(inObject.id, new NetworkSolutionPlayer(inObject.playerId));
	}

	public static NetworkSolutionPlayer DecodeNetPlayer(SNetPlayer inObject)
	{
		return new NetworkSolutionPlayer(inObject.id);
	}
}
